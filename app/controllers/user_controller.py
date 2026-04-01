import uuid
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserListResponse, UserResponse, UserUpdate
from app.services import user_service
from app.utils.pagination import PaginationParams


async def create_user(db: AsyncSession, payload: UserCreate) -> UserResponse:
    user = await user_service.create_user(db, payload)
    return UserResponse.model_validate(user)


async def get_user(db: AsyncSession, user_id: uuid.UUID) -> UserResponse:
    user = await user_service.get_active_user(db, user_id)
    return UserResponse.model_validate(user)


async def update_user(
    db: AsyncSession, user_id: uuid.UUID, payload: UserUpdate
) -> UserResponse:
    user = await user_service.update_user(db, user_id, payload)
    return UserResponse.model_validate(user)


async def list_users(
    db: AsyncSession, pagination: PaginationParams
) -> UserListResponse:
    total, users = await user_service.list_users(db, skip=pagination.skip, limit=pagination.limit)
    return UserListResponse(
        total=total,
        items=[UserResponse.model_validate(u) for u in users],
    )


async def delete_user(db: AsyncSession, user_id: uuid.UUID) -> None:
    await user_service.soft_delete_user(db, user_id)


async def get_me(current_user: User) -> UserResponse:
    return UserResponse.model_validate(current_user)
