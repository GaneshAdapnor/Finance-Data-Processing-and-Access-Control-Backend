from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Extract and validate the JWT, then load the corresponding user."""
    try:
        payload = decode_access_token(token)
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise UnauthorizedError("Token payload is missing subject.")
    except JWTError:
        raise UnauthorizedError("Could not validate credentials.")

    result = await db.execute(
        select(User).where(User.id == user_id, User.is_deleted.is_(False))
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise UnauthorizedError("User account not found.")
    if not user.is_active:
        raise UnauthorizedError("User account is inactive.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    """
    Returns a FastAPI dependency that enforces role-based access.

    Usage:
        @router.get("/admin-only", dependencies=[Depends(require_roles(UserRole.ADMIN))])
    """
    async def role_guard(current_user: CurrentUser) -> User:
        if current_user.role not in roles:
            raise ForbiddenError(
                f"This action requires one of the following roles: "
                f"{', '.join(r.value for r in roles)}."
            )
        return current_user

    return role_guard


# Convenience aliases used in route definitions
require_viewer = Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))
require_analyst = Depends(require_roles(UserRole.ANALYST, UserRole.ADMIN))
require_admin = Depends(require_roles(UserRole.ADMIN))
