import os
import shutil
import tempfile
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from ..config import settings
from ..database import get_session
from ..models import ActivityLog, CheckReceipt, DuplicateAlert, FileRecord
from ..schemas import (ActivityResponse, CheckResponse, DuplicateMatch, DuplicateRiskItem, FileCompareResponse,
                       MatchedFile, OverrideRequest, OverrideResponse, StatsResponse, UploadResponse)
from ..services.alerts import alert_hub
from ..services.file_compare import SUPPORTED_EXTENSIONS, compare_file_paths
from ..services.fingerprints import file_fingerprints, hamming_similarity

router = APIRouter(prefix="/api/v1", tags=["DDAS"])


async def write_upload_to_temp(upload: UploadFile) -> Path:
    """Stream a client upload with a hard limit, returning a private temporary path."""
    suffix = Path(upload.filename or "upload.bin").suffix
    descriptor, raw_path = tempfile.mkstemp(prefix="ddas-", suffix=suffix)
    total = 0
    try:
        with os.fdopen(descriptor, "wb") as output:
            while block := await upload.read(1024 * 1024):
                total += len(block)
                if total > settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail="File exceeds MAX_UPLOAD_BYTES")
                output.write(block)
        return Path(raw_path)
    except Exception:
        Path(raw_path).unlink(missing_ok=True)
        raise
    finally:
        await upload.close()


def matched_file(record: FileRecord) -> MatchedFile:
    return MatchedFile(id=record.id, filename=record.filename, uploader_id=record.uploader_id,
                       department=record.department, size_bytes=record.size_bytes,
                       created_at=record.created_at)


def is_receipt_expired(expires_at: datetime) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at < datetime.now(timezone.utc)


async def find_match(session: AsyncSession, sha256: str, fuzzy: str, size: int) -> DuplicateMatch | None:
    exact = await session.scalar(select(FileRecord).where(FileRecord.sha256 == sha256))
    if exact:
        return DuplicateMatch(kind="exact", similarity_score=100, file=matched_file(exact))

    # Size is a cheap, indexed prefilter. SimHash's Hamming similarity decides the match.
    lower, upper = int(size * 0.75), int(size * 1.25) + 1
    candidates = (await session.scalars(
        select(FileRecord).where(FileRecord.size_bytes.between(lower, upper)).limit(5_000)
    )).all()
    best: tuple[int, FileRecord] | None = None
    for candidate in candidates:
        score = hamming_similarity(fuzzy, candidate.fuzzy_hash)
        if best is None or score > best[0]:
            best = (score, candidate)
    if best and best[0] >= settings.near_duplicate_threshold:
        return DuplicateMatch(kind="near", similarity_score=best[0], file=matched_file(best[1]))
    return None


@router.get("/supported-formats")
async def supported_formats() -> dict:
    return {
        "engine": "SHA-256 exact match + Blake2b SimHash near-duplicate",
        "supportedExtensions": sorted(SUPPORTED_EXTENSIONS),
        "description": "Compare CSV, TXT, PDF, ZIP, JSON, and other research file formats.",
    }


@router.post("/compare-files", response_model=FileCompareResponse)
async def compare_files(
    file_a: UploadFile = File(...),
    file_b: UploadFile = File(...),
) -> FileCompareResponse:
    """Novelty: cross-format institutional file compare lab — dual fingerprint engine."""
    name_a = file_a.filename or "file_a.bin"
    name_b = file_b.filename or "file_b.bin"
    temp_a = await write_upload_to_temp(file_a)
    temp_b = await write_upload_to_temp(file_b)
    try:
        result = compare_file_paths(temp_a, temp_b, name_a, name_b)
        return FileCompareResponse(**result)
    finally:
        temp_a.unlink(missing_ok=True)
        temp_b.unlink(missing_ok=True)


@router.post("/check-upload", response_model=CheckResponse)
async def check_upload(
    file: UploadFile = File(...),
    uploader_id: str = Form(..., min_length=1, max_length=128),
    department: str | None = Form(default=None, max_length=128),
    session: AsyncSession = Depends(get_session),
) -> CheckResponse:
    """Check a file without storing it. A short-lived receipt authorizes a later unique upload."""
    filename = file.filename or "upload.bin"
    temp_path = await write_upload_to_temp(file)
    try:
        sha256, fuzzy, size = file_fingerprints(temp_path)
    finally:
        temp_path.unlink(missing_ok=True)
    match = await find_match(session, sha256, fuzzy, size)
    now = datetime.now(timezone.utc)
    receipt = CheckReceipt(uploader_id=uploader_id, filename=filename,
                           sha256=sha256, fuzzy_hash=fuzzy, size_bytes=size,
                           matched_file_id=match.file.id if match else None,
                           match_kind=match.kind if match else None,
                           similarity_score=match.similarity_score if match else None,
                           expires_at=now + timedelta(seconds=settings.check_ttl_seconds))
    activity = ActivityLog(file_id=match.file.id if match else None, uploader_id=uploader_id,
                           department=department, filename=receipt.filename, size_bytes=size,
                           action="duplicate_detected" if match else "check_unique",
                           exact_match=bool(match and match.kind == "exact"),
                           similarity_score=match.similarity_score if match else None)
    session.add_all([receipt, activity])
    await session.flush()
    if match:
        session.add(DuplicateAlert(activity_id=activity.id, matched_file_id=match.file.id,
                                   similarity_score=match.similarity_score, resolved_action="pending"))
    await session.commit()
    if match:
        await alert_hub.publish({"type": "duplicate_detected", "receipt_id": str(receipt.id),
            "uploader_id": uploader_id, "filename": receipt.filename,
            "duplicate": match.model_dump(mode="json")})
    return CheckResponse(receipt_id=receipt.id, status="duplicate" if match else "unique",
                         sha256=sha256, size_bytes=size, duplicate=match, expires_at=receipt.expires_at)


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_unique(
    file: UploadFile = File(...),
    receipt_id: uuid.UUID = Form(...),
    uploader_id: str = Form(..., min_length=1, max_length=128),
    department: str | None = Form(default=None, max_length=128),
    session: AsyncSession = Depends(get_session),
) -> UploadResponse:
    """Persist exactly one new canonical file after a matching unique check receipt."""
    filename, content_type = file.filename or "upload.bin", file.content_type
    temp_path = await write_upload_to_temp(file)
    destination: Path | None = None
    try:
        sha256, fuzzy, size = file_fingerprints(temp_path)
        receipt = await session.scalar(select(CheckReceipt).where(CheckReceipt.id == receipt_id).with_for_update())
        if not receipt or receipt.consumed or is_receipt_expired(receipt.expires_at):
            raise HTTPException(status_code=409, detail="Check receipt is invalid, consumed, or expired")
        if (receipt.uploader_id, receipt.filename, receipt.sha256, receipt.size_bytes) != (uploader_id, filename, sha256, size):
            raise HTTPException(status_code=422, detail="Uploaded file does not match the check receipt")
        if receipt.matched_file_id:
            raise HTTPException(status_code=409, detail={"code": "duplicate_detected", "matched_file_id": str(receipt.matched_file_id), "next_action": "submit /duplicate-overrides with a reason"})
        # Mandatory transactional re-check protects against concurrent check/upload races.
        existing = await session.scalar(select(FileRecord).where(FileRecord.sha256 == sha256).with_for_update())
        if existing:
            raise HTTPException(status_code=409, detail={"code": "duplicate_race", "matched_file_id": str(existing.id)})
        storage_key = f"{sha256[:2]}/{sha256}"
        destination = settings.storage_root / storage_key
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise HTTPException(status_code=409, detail="Storage key already exists; retry after investigation")
        record = FileRecord(sha256=sha256, fuzzy_hash=fuzzy, filename=filename,
                            content_type=content_type, size_bytes=size, uploader_id=uploader_id,
                            department=department, storage_key=storage_key)
        receipt.consumed = True
        session.add(record)
        await session.flush()
        session.add(ActivityLog(file_id=record.id, uploader_id=uploader_id, department=department,
                                filename=record.filename, size_bytes=size, action="stored",
                                exact_match=False, similarity_score=None))
        # Move only after all validation has passed; an error rolls back and temp is removed below.
        shutil.move(str(temp_path), str(destination))
        await session.commit()
        return UploadResponse(file_id=record.id, sha256=sha256, size_bytes=size)
    except Exception:
        await session.rollback()
        if destination and destination.exists():
            destination.unlink(missing_ok=True)
        raise
    finally:
        temp_path.unlink(missing_ok=True)


@router.post("/duplicate-overrides", response_model=OverrideResponse)
async def log_duplicate_override(body: OverrideRequest, uploader_id: str = Query(..., min_length=1, max_length=128),
                                 session: AsyncSession = Depends(get_session)) -> OverrideResponse:
    receipt = await session.scalar(select(CheckReceipt).where(CheckReceipt.id == body.receipt_id).with_for_update())
    if not receipt or receipt.uploader_id != uploader_id or is_receipt_expired(receipt.expires_at):
        raise HTTPException(status_code=409, detail="Check receipt is invalid or expired")
    target = await session.get(FileRecord, body.matched_file_id)
    if not target:
        raise HTTPException(status_code=404, detail="Matched canonical file does not exist")
    activity = ActivityLog(file_id=target.id, uploader_id=uploader_id, department=body.department,
                           filename=receipt.filename, size_bytes=receipt.size_bytes, action="duplicate_overridden",
                           exact_match=receipt.sha256 == target.sha256,
                           similarity_score=100 if receipt.sha256 == target.sha256 else hamming_similarity(receipt.fuzzy_hash, target.fuzzy_hash))
    session.add(activity)
    await session.flush()
    session.add(DuplicateAlert(activity_id=activity.id, matched_file_id=target.id,
                               similarity_score=activity.similarity_score or 0,
                               resolved_action="override", override_reason=body.reason.strip()))
    receipt.consumed = True
    await session.commit()
    return OverrideResponse(storage_reused_bytes=target.size_bytes, matched_file_id=target.id)


@router.get("/dashboard-stats", response_model=StatsResponse)
async def dashboard_stats(session: AsyncSession = Depends(get_session)) -> StatsResponse:
    total_files, unique_bytes = (await session.execute(select(func.count(FileRecord.id), func.coalesce(func.sum(FileRecord.size_bytes), 0)))).one()
    checks = await session.scalar(select(func.count(ActivityLog.id)).where(ActivityLog.action.in_(["check_unique", "duplicate_detected"]))) or 0
    duplicates = await session.scalar(select(func.count(ActivityLog.id)).where(ActivityLog.action == "duplicate_detected")) or 0
    saved = await session.scalar(select(func.coalesce(func.sum(ActivityLog.size_bytes), 0)).where(ActivityLog.action.in_(["duplicate_detected", "duplicate_overridden"]))) or 0
    day = func.date(ActivityLog.created_at).label("day")
    rows = (await session.execute(select(day, func.count(ActivityLog.id), func.sum(case((ActivityLog.action == "duplicate_detected", 1), else_=0))).group_by(day).order_by(day))).all()
    departments = (await session.execute(select(func.coalesce(ActivityLog.department, "Unassigned"), func.count(ActivityLog.id), func.coalesce(func.sum(case((ActivityLog.action == "duplicate_detected", ActivityLog.size_bytes), else_=0)), 0)).group_by(func.coalesce(ActivityLog.department, "Unassigned")).order_by(func.count(ActivityLog.id).desc()))).all()
    return StatsResponse(total_unique_files=total_files, total_unique_storage_bytes=unique_bytes,
        storage_saved_bytes=saved, duplicate_rate_percent=round((duplicates / checks * 100) if checks else 0, 2), checks_total=checks,
        trend=[{"date": str(row[0]), "checks": row[1], "duplicates": row[2]} for row in rows],
        department_breakdown=[{"department": row[0], "events": row[1], "duplicate_saved_bytes": row[2]} for row in departments])


@router.get("/recent-activity", response_model=list[ActivityResponse])
async def recent_activity(limit: int = Query(25, ge=1, le=100), session: AsyncSession = Depends(get_session)) -> list[ActivityResponse]:
    records = (await session.scalars(select(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(limit))).all()
    return [ActivityResponse.model_validate(record, from_attributes=True) for record in records]
