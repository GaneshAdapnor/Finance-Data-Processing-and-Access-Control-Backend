from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.dashboard import (
    CategoryTotal,
    DashboardAnalytics,
    DashboardSummary,
    MonthlyTrend,
)
from app.schemas.financial_record import RecordResponse
from app.services import dashboard_service


async def get_summary(db: AsyncSession, current_user: User) -> DashboardSummary:
    return await dashboard_service.get_summary(db, current_user)


async def get_analytics(db: AsyncSession, current_user: User) -> DashboardAnalytics:
    return await dashboard_service.get_full_analytics(db, current_user)


async def get_category_totals(
    db: AsyncSession, current_user: User
) -> list[CategoryTotal]:
    return await dashboard_service.get_category_totals(db, current_user)


async def get_monthly_trends(
    db: AsyncSession, current_user: User, months: int = 12
) -> list[MonthlyTrend]:
    return await dashboard_service.get_monthly_trends(db, current_user, months)


async def get_recent_transactions(
    db: AsyncSession, current_user: User, limit: int = 10
) -> list[RecordResponse]:
    return await dashboard_service.get_recent_transactions(db, current_user, limit)
