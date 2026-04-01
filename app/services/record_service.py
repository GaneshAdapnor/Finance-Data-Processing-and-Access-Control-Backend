import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.financial_record import FinancialRecord
from app.models.user import User, UserRole
from app.schemas.financial_record import PaginatedRecordResponse, RecordCreate, RecordFilter, RecordUpdate


async def _get_record_or_404(
    db: AsyncSession, record_id: uuid.UUID
) -> FinancialRecord:
    result = await db.execute(
        select(FinancialRecord).where(
            FinancialRecord.id == record_id,
            FinancialRecord.is_deleted.is_(False),
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        raise NotFoundError("Financial record")
    return record


def _assert_ownership_or_admin(record: FinancialRecord, current_user: User) -> None:
    """Non-admin users can only touch their own records."""
    if current_user.role != UserRole.ADMIN and record.user_id != current_user.id:
        raise ForbiddenError("You do not have access to this record.")


async def create_record(
    db: AsyncSession, user_id: uuid.UUID, payload: RecordCreate
) -> FinancialRecord:
    record = FinancialRecord(
        user_id=user_id,
        amount=payload.amount,
        type=payload.type,
        category=payload.category,
        date=payload.date,
        notes=payload.notes,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


async def get_record(
    db: AsyncSession, record_id: uuid.UUID, current_user: User
) -> FinancialRecord:
    record = await _get_record_or_404(db, record_id)
    _assert_ownership_or_admin(record, current_user)
    return record


async def list_records(
    db: AsyncSession,
    current_user: User,
    filters: RecordFilter,
    skip: int,
    limit: int,
) -> tuple[int, list[FinancialRecord]]:
    query = select(FinancialRecord).where(FinancialRecord.is_deleted.is_(False))

    # Non-admins see only their own records
    if current_user.role != UserRole.ADMIN:
        query = query.where(FinancialRecord.user_id == current_user.id)

    if filters.type is not None:
        query = query.where(FinancialRecord.type == filters.type)
    if filters.category is not None:
        query = query.where(
            FinancialRecord.category.ilike(f"%{filters.category}%")
        )
    if filters.date_from is not None:
        query = query.where(FinancialRecord.date >= filters.date_from)
    if filters.date_to is not None:
        query = query.where(FinancialRecord.date <= filters.date_to)
    if filters.search is not None:
        search_term = f"%{filters.search}%"
        query = query.where(
            or_(
                FinancialRecord.category.ilike(search_term),
                FinancialRecord.notes.ilike(search_term),
            )
        )

    total_result = await db.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = total_result.scalar_one()

    result = await db.execute(
        query.order_by(FinancialRecord.date.desc(), FinancialRecord.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return total, list(result.scalars().all())


async def update_record(
    db: AsyncSession,
    record_id: uuid.UUID,
    current_user: User,
    payload: RecordUpdate,
) -> FinancialRecord:
    record = await _get_record_or_404(db, record_id)
    _assert_ownership_or_admin(record, current_user)

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)

    await db.flush()
    await db.refresh(record)
    return record


async def soft_delete_record(
    db: AsyncSession, record_id: uuid.UUID, current_user: User
) -> None:
    record = await _get_record_or_404(db, record_id)
    _assert_ownership_or_admin(record, current_user)
    record.is_deleted = True
    await db.flush()
