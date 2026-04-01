import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.financial_record import (
    PaginatedRecordResponse,
    RecordCreate,
    RecordFilter,
    RecordResponse,
    RecordUpdate,
)
from app.services import record_service
from app.utils.pagination import PaginationParams


async def create_record(
    db: AsyncSession, current_user: User, payload: RecordCreate
) -> RecordResponse:
    record = await record_service.create_record(db, current_user.id, payload)
    return RecordResponse.model_validate(record)


async def get_record(
    db: AsyncSession, record_id: uuid.UUID, current_user: User
) -> RecordResponse:
    record = await record_service.get_record(db, record_id, current_user)
    return RecordResponse.model_validate(record)


async def list_records(
    db: AsyncSession,
    current_user: User,
    filters: RecordFilter,
    pagination: PaginationParams,
) -> PaginatedRecordResponse:
    total, records = await record_service.list_records(
        db, current_user, filters, skip=pagination.skip, limit=pagination.limit
    )
    return PaginatedRecordResponse(
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        items=[RecordResponse.model_validate(r) for r in records],
    )


async def update_record(
    db: AsyncSession,
    record_id: uuid.UUID,
    current_user: User,
    payload: RecordUpdate,
) -> RecordResponse:
    record = await record_service.update_record(db, record_id, current_user, payload)
    return RecordResponse.model_validate(record)


async def delete_record(
    db: AsyncSession, record_id: uuid.UUID, current_user: User
) -> None:
    await record_service.soft_delete_record(db, record_id, current_user)
