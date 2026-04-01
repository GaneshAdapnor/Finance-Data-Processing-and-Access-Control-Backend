from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import auth_controller
from app.db.session import get_db
from app.middleware.rate_limit import limiter
from app.schemas.auth import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Obtain a JWT access token",
)
@limiter.limit("10/minute")
async def login(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    # OAuth2PasswordRequestForm sends `username` + `password` as form fields.
    # We treat `username` as the email so Swagger's Authorize button works.
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> TokenResponse:
    """
    Authenticate with **email** (in the `username` field) and **password**.

    Returns a Bearer token. In Swagger UI, use the **Authorize** button and
    enter your email in the *username* field.
    """
    payload = LoginRequest(email=form_data.username, password=form_data.password)
    return await auth_controller.login(db, payload)
