import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import AppAlert, Dataset, DownloadRecord, User
from ..schemas import (
    DownloadCheckRequest,
    DownloadCheckResponse,
    DownloadRecordRequest,
    DownloadRecordResponse,
    DownloadSchema,
    DuplicateDetails,
)

router = APIRouter(prefix="/downloads", tags=["Downloads & Duplication Check"])


def format_download(d: DownloadRecord) -> DownloadSchema:
    return DownloadSchema(
        id=d.id,
        datasetId=d.dataset_id,
        datasetSlug=d.dataset_slug,
        datasetName=d.dataset_name,
        size=d.size,
        format=d.format,
        downloadedAt=d.downloaded_at,
        userEmail=d.user_email,
        status=d.status,
        duplicatePreventionStatus=d.duplicate_prevention_status,
    )


@router.post("/check", response_model=DownloadCheckResponse)
async def check_duplication(
    payload: DownloadCheckRequest, session: AsyncSession = Depends(get_session)
) -> DownloadCheckResponse:
    dataset = await session.scalar(
        select(Dataset).where(or_(Dataset.id == payload.datasetId, Dataset.slug == payload.datasetId))
    )
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found for duplication verification."
        )

    existing_copy = json.loads(dataset.existing_copy_json) if dataset.existing_copy_json else None

    if existing_copy and existing_copy.get("hasCopy"):
        score = existing_copy.get("similarityScore", 99.4)
        return DownloadCheckResponse(
            isDuplicate=True,
            similarityScore=f"{score}%",
            duplicateDetails=DuplicateDetails(
                datasetId=dataset.id,
                datasetSlug=dataset.slug,
                datasetName=dataset.name,
                size=dataset.size,
                format=dataset.format,
                timePeriod=dataset.time_period,
                spatialDomain=dataset.spatial_domain,
                source=dataset.source,
                checksum=dataset.checksum,
                existingUser=existing_copy.get("downloadedBy", "Institutional Researcher"),
                userEmail=existing_copy.get("userEmail", "user@ddas.in"),
                location=existing_copy.get("location", "Local Campus Workstation"),
                timestamp=existing_copy.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ),
        )

    return DownloadCheckResponse(
        isDuplicate=False,
        message="No existing duplicate copy found in institute repository.",
    )


@router.post("", response_model=DownloadRecordResponse)
async def record_download(
    payload: DownloadRecordRequest, session: AsyncSession = Depends(get_session)
) -> DownloadRecordResponse:
    dataset = await session.scalar(
        select(Dataset).where(or_(Dataset.id == payload.datasetId, Dataset.slug == payload.datasetId))
    )
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found for download registration."
        )

    user = None
    if payload.userId:
        user = await session.scalar(select(User).where(or_(User.id == payload.userId, User.email == payload.userId)))
    
    if not user:
        user_email = payload.userId if (payload.userId and "@" in payload.userId) else "user@ddas.in"
        user_name = "Institutional Researcher"
        user_dept = "Computer Science & Engineering"
    else:
        user_email = user.email
        user_name = user.full_name
        user_dept = user.department

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    download_status = payload.status or "Downloaded"
    dup_prevention_status = (
        "Duplicate Detected (Downloaded Anyway)"
        if download_status == "Downloaded anyway"
        else "Clean Download"
    )

    download_rec = DownloadRecord(
        dataset_id=dataset.id,
        dataset_slug=dataset.slug,
        dataset_name=dataset.name,
        size=dataset.size,
        format=dataset.format,
        downloaded_at=now_str,
        user_email=user_email,
        status=download_status,
        duplicate_prevention_status=dup_prevention_status,
    )
    session.add(download_rec)

    existing_copy = json.loads(dataset.existing_copy_json) if dataset.existing_copy_json else None

    if download_status == "Downloaded anyway" and existing_copy:
        new_alert = AppAlert(
            dataset_id=dataset.id,
            dataset_slug=dataset.slug,
            dataset_name=dataset.name,
            alert_type="Institute Copy Overlap",
            similarity_score=f"{existing_copy.get('similarityScore', 99.4)}%",
            timestamp=now_str,
            requesting_user=user_name,
            requesting_user_email=user_email,
            requesting_dept=user_dept,
            existing_user=existing_copy.get("downloadedBy", "Previous Researcher"),
            existing_location=existing_copy.get("location", "Campus Node"),
            status="Downloaded Anyway",
            size=dataset.size,
        )
        session.add(new_alert)

    # Update existing copy metadata on dataset
    updated_copy = {
        "hasCopy": True,
        "downloadedBy": f"{user_name} ({user_dept})",
        "userEmail": user_email,
        "location": "Local Campus Workstation / Storage Node",
        "timestamp": now_str,
        "similarityScore": 99.8,
    }
    dataset.existing_copy_json = json.dumps(updated_copy)

    await session.commit()
    await session.refresh(download_rec)

    return DownloadRecordResponse(
        success=True,
        download=format_download(download_rec),
        message="Download registered successfully.",
    )


@router.get("", response_model=list[DownloadSchema])
async def get_downloads(
    userEmail: str | None = Query(default=None), session: AsyncSession = Depends(get_session)
) -> list[DownloadSchema]:
    stmt = select(DownloadRecord).order_by(DownloadRecord.downloaded_at.desc())
    if userEmail:
        stmt = stmt.where(DownloadRecord.user_email.ilike(userEmail.strip()))
    
    result = await session.scalars(stmt)
    downloads = result.all()
    return [format_download(d) for d in downloads]
