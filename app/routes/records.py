import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import record_controller
from app.core.dependencies import CurrentUser, require_roles
from app.db.session import get_db
from app.models.financial_record import RecordType
from app.models.user import UserRole
from app.schemas.financial_record import (
    PaginatedRecordResponse,
    RecordCreate,
    RecordFilter,
    RecordResponse,
    RecordUpdate,
)
from app.utils.pagination import PaginationParams
from datetime import date

router = APIRouter(prefix="/records", tags=["Financial Records"])


def _build_filter(
    type: RecordType | None = Query(default=None),
    category: str | None = Query(default=None),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    search: str | None = Query(default=None, description="Search in category and notes"),
) -> RecordFilter:
    return RecordFilter(
        type=type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        search=search,
    )


@router.post(
    "/",
    response_model=RecordResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a financial record (Analyst / Admin)",
    dependencies=[Depends(require_roles(UserRole.ANALYST, UserRole.ADMIN))],
)
async def create_record(
    payload: RecordCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> RecordResponse:
    return await record_controller.create_record(db, current_user, payload)


@router.get(
    "/",
    response_model=PaginatedRecordResponse,
    summary="List financial records with filtering + pagination (all roles)",
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
async def list_records(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
    filters: Annotated[RecordFilter, Depends(_build_filter)],
    pagination: Annotated[PaginationParams, Depends()],
) -> PaginatedRecordResponse:
    return await record_controller.list_records(db, current_user, filters, pagination)


@router.get(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Get a single financial record (all roles)",
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
async def get_record(
    record_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> RecordResponse:
    return await record_controller.get_record(db, record_id, current_user)


@router.patch(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Update a financial record (Analyst / Admin)",
    dependencies=[Depends(require_roles(UserRole.ANALYST, UserRole.ADMIN))],
)
async def update_record(
    record_id: uuid.UUID,
    payload: RecordUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> RecordResponse:
    return await record_controller.update_record(db, record_id, current_user, payload)


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a financial record (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_record(
    record_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser,
) -> None:
    await record_controller.delete_record(db, record_id, current_user)
