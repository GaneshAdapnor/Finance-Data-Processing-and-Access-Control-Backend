import uuid
from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_record import FinancialRecord, RecordType
from app.models.user import User, UserRole
from app.schemas.dashboard import (
    CategoryTotal,
    DashboardAnalytics,
    DashboardSummary,
    MonthlyTrend,
)
from app.schemas.financial_record import RecordResponse


def _base_records_query(current_user: User):
    """Active records filtered by ownership for non-admin users."""
    query = select(FinancialRecord).where(FinancialRecord.is_deleted.is_(False))
    if current_user.role != UserRole.ADMIN:
        query = query.where(FinancialRecord.user_id == current_user.id)
    return query


async def get_summary(db: AsyncSession, current_user: User) -> DashboardSummary:
    subquery = _base_records_query(current_user).subquery()

    result = await db.execute(
        select(
            func.coalesce(
                func.sum(case((subquery.c.type == RecordType.INCOME, subquery.c.amount), else_=0)),
                Decimal("0"),
            ).label("total_income"),
            func.coalesce(
                func.sum(case((subquery.c.type == RecordType.EXPENSE, subquery.c.amount), else_=0)),
                Decimal("0"),
            ).label("total_expenses"),
            func.count().label("total_records"),
        )
    )
    row = result.one()
    return DashboardSummary(
        total_income=row.total_income,
        total_expenses=row.total_expenses,
        net_balance=row.total_income - row.total_expenses,
        total_records=row.total_records,
    )


async def get_category_totals(
    db: AsyncSession, current_user: User
) -> list[CategoryTotal]:
    subquery = _base_records_query(current_user).subquery()

    result = await db.execute(
        select(
            subquery.c.category,
            subquery.c.type,
            func.sum(subquery.c.amount).label("total"),
            func.count().label("count"),
        ).group_by(subquery.c.category, subquery.c.type)
        .order_by(func.sum(subquery.c.amount).desc())
    )
    return [
        CategoryTotal(category=row.category, type=row.type, total=row.total, count=row.count)
        for row in result.all()
    ]


async def get_monthly_trends(
    db: AsyncSession, current_user: User, months: int = 12
) -> list[MonthlyTrend]:
    subquery = _base_records_query(current_user).subquery()

    result = await db.execute(
        select(
            func.extract("year", subquery.c.date).label("year"),
            func.extract("month", subquery.c.date).label("month"),
            func.coalesce(
                func.sum(case((subquery.c.type == RecordType.INCOME, subquery.c.amount), else_=0)),
                Decimal("0"),
            ).label("income"),
            func.coalesce(
                func.sum(case((subquery.c.type == RecordType.EXPENSE, subquery.c.amount), else_=0)),
                Decimal("0"),
            ).label("expenses"),
        )
        .group_by("year", "month")
        .order_by("year", "month")
        .limit(months)
    )
    return [
        MonthlyTrend(
            year=int(row.year),
            month=int(row.month),
            income=row.income,
            expenses=row.expenses,
            net=row.income - row.expenses,
        )
        for row in result.all()
    ]


async def get_recent_transactions(
    db: AsyncSession, current_user: User, limit: int = 10
) -> list[RecordResponse]:
    base = _base_records_query(current_user)
    result = await db.execute(
        base.order_by(FinancialRecord.date.desc(), FinancialRecord.created_at.desc())
        .limit(limit)
    )
    return [RecordResponse.model_validate(r) for r in result.scalars().all()]


async def get_full_analytics(db: AsyncSession, current_user: User) -> DashboardAnalytics:
    summary, categories, trends, recent = (
        await get_summary(db, current_user),
        await get_category_totals(db, current_user),
        await get_monthly_trends(db, current_user),
        await get_recent_transactions(db, current_user),
    )
    return DashboardAnalytics(
        summary=summary,
        category_totals=categories,
        monthly_trends=trends,
        recent_transactions=recent,
    )
