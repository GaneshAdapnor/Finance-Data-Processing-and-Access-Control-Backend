from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import dashboard_controller
from app.core.dependencies import CurrentUser, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.dashboard import (
    CategoryTotal,
    DashboardAnalytics,
    DashboardSummary,
    MonthlyTrend,
)
from app.schemas.financial_record import RecordResponse

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# Summary is available to ALL authenticated roles (Viewer, Analyst, Admin)
_all_roles = Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))

# Full analytics are restricted to Analyst and Admin
_analyst_up = Depends(require_roles(UserRole.ANALYST, UserRole.ADMIN))


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Total income, expenses, and net balance (all roles)",
    dependencies=[_all_roles],
)
async def get_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> DashboardSummary:
    return await dashboard_controller.get_summary(db, current_user)


@router.get(
    "/analytics",
    response_model=DashboardAnalytics,
    summary="Full analytics bundle — summary + categories + trends + recent (Analyst / Admin)",
    dependencies=[_analyst_up],
)
async def get_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> DashboardAnalytics:
    return await dashboard_controller.get_analytics(db, current_user)


@router.get(
    "/categories",
    response_model=list[CategoryTotal],
    summary="Category-wise totals (Analyst / Admin)",
    dependencies=[_analyst_up],
)
async def get_category_totals(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> list[CategoryTotal]:
    return await dashboard_controller.get_category_totals(db, current_user)


@router.get(
    "/trends",
    response_model=list[MonthlyTrend],
    summary="Monthly income vs expense trends (Analyst / Admin)",
    dependencies=[_analyst_up],
)
async def get_monthly_trends(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    months: int = Query(default=12, ge=1, le=60, description="Number of months to return"),
) -> list[MonthlyTrend]:
    return await dashboard_controller.get_monthly_trends(db, current_user, months)


@router.get(
    "/recent",
    response_model=list[RecordResponse],
    summary="Recent transactions (all roles)",
    dependencies=[_all_roles],
)
async def get_recent_transactions(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    limit: int = Query(default=10, ge=1, le=50),
) -> list[RecordResponse]:
    return await dashboard_controller.get_recent_transactions(db, current_user, limit)
