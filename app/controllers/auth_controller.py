from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.auth import LoginRequest, TokenResponse
from app.services import auth_service


async def login(db: AsyncSession, payload: LoginRequest) -> TokenResponse:
    user = await auth_service.authenticate_user(db, payload.email, payload.password)
    return auth_service.issue_token(user)
