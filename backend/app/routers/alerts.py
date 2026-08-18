from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import AppAlert
from ..schemas import AppAlertSchema

router = APIRouter(prefix="/alerts", tags=["Alerts"])


def format_alert(a: AppAlert) -> AppAlertSchema:
    return AppAlertSchema(
        id=a.id,
        datasetId=a.dataset_id,
        datasetSlug=a.dataset_slug,
        datasetName=a.dataset_name,
        alertType=a.alert_type,
        similarityScore=a.similarity_score,
        timestamp=a.timestamp,
        requestingUser=a.requesting_user,
        requestingUserEmail=a.requesting_user_email,
        requestingDept=a.requesting_dept,
        existingUser=a.existing_user,
        existingLocation=a.existing_location,
        status=a.status,
        size=a.size,
    )


@router.get("/my", response_model=list[AppAlertSchema])
async def get_my_alerts(
    userEmail: str | None = Query(default=None),
    userFullName: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[AppAlertSchema]:
    stmt = select(AppAlert).order_by(AppAlert.timestamp.desc())
    if userEmail:
        # Super-user "user@ddas.in" sees all alerts; others see only their own
        if userEmail.strip().lower() != "user@ddas.in":
            stmt = stmt.where(
                AppAlert.requesting_user_email.ilike(userEmail.strip())
            )
    result = await session.scalars(stmt)
    alerts = result.all()
    return [format_alert(a) for a in alerts]


@router.get("/system", response_model=list[AppAlertSchema])
async def get_system_alerts(session: AsyncSession = Depends(get_session)) -> list[AppAlertSchema]:
    stmt = select(AppAlert).order_by(AppAlert.timestamp.desc())
    result = await session.scalars(stmt)
    alerts = result.all()
    return [format_alert(a) for a in alerts]
