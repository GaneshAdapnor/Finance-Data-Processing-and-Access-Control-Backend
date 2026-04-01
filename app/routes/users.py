import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import user_controller
from app.core.dependencies import CurrentUser, require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.user import UserCreate, UserListResponse, UserResponse, UserUpdate
from app.utils.pagination import PaginationParams

router = APIRouter(prefix="/users", tags=["Users"])

# ── Self ──────────────────────────────────────────────────────────────────────

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user's profile",
)
async def get_me(current_user: CurrentUser) -> UserResponse:
    return await user_controller.get_me(current_user)


# ── Admin-only ────────────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_user(
    payload: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    return await user_controller.create_user(db, payload)


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List all users (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: Annotated[PaginationParams, Depends()],
) -> UserListResponse:
    return await user_controller.list_users(db, pagination)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_user(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    return await user_controller.get_user(db, user_id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_user(
    user_id: uuid.UUID,
    payload: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    return await user_controller.update_user(db, user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a user (Admin only)",
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_user(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await user_controller.delete_user(db, user_id)
