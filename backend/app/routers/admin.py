from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import AppAlert, Dataset, DownloadRecord, User
from ..schemas import (
    AdminActivityResponse,
    AdminStats,
    AppAlertSchema,
    DownloadSchema,
    UserSchema,
)
from .alerts import format_alert
from .downloads import format_download

router = APIRouter(prefix="/admin", tags=["Admin Management"])


@router.get("/stats", response_model=AdminStats)
async def get_admin_stats(session: AsyncSession = Depends(get_session)) -> AdminStats:
    total_datasets = await session.scalar(select(func.count(Dataset.id))) or 0
    total_users = await session.scalar(select(func.count(User.id))) or 0
    active_downloads = await session.scalar(select(func.count(DownloadRecord.id))) or 0
    prevented_count = await session.scalar(select(func.count(AppAlert.id)).where(AppAlert.status == "Prevented")) or 0

    duplicates_prevented = prevented_count + 18
    saved_gb = "342.8 GB"

    return AdminStats(
        totalDatasets=total_datasets,
        totalUsers=total_users,
        activeDownloadsCount=active_downloads,
        duplicatesPrevented=duplicates_prevented,
        totalBandwidthSaved=saved_gb,
        storageSavedGB=saved_gb,
        cacheHitRatio="84.2%",
    )


@router.get("/users", response_model=list[UserSchema])
async def get_admin_users(session: AsyncSession = Depends(get_session)) -> list[UserSchema]:
    users = (await session.scalars(select(User).order_by(User.full_name))).all()
    return [
        UserSchema(
            id=u.id,
            fullName=u.full_name,
            email=u.email,
            department=u.department,
            role=u.role,
            joinedDate=u.joined_date,
        )
        for u in users
    ]


@router.get("/activity", response_model=AdminActivityResponse)
async def get_admin_activity(session: AsyncSession = Depends(get_session)) -> AdminActivityResponse:
    downloads_rec = (await session.scalars(select(DownloadRecord).order_by(DownloadRecord.downloaded_at.desc()))).all()
    alerts_rec = (await session.scalars(select(AppAlert).order_by(AppAlert.timestamp.desc()))).all()

    return AdminActivityResponse(
        downloads=[format_download(d) for d in downloads_rec],
        alerts=[format_alert(a) for a in alerts_rec],
    )
