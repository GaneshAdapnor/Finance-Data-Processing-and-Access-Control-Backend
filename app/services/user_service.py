import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate


async def get_active_user(db: AsyncSession, user_id: uuid.UUID) -> User:
    result = await db.execute(
        select(User).where(User.id == user_id, User.is_deleted.is_(False))
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise NotFoundError("User")
    return user


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(
        select(User).where(User.email == email, User.is_deleted.is_(False))
    )
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, payload: UserCreate) -> User:
    if await get_user_by_email(db, payload.email):
        raise ConflictError(f"A user with email '{payload.email}' already exists.")

    username_exists = await db.execute(
        select(User).where(User.username == payload.username)
    )
    if username_exists.scalar_one_or_none():
        raise ConflictError(f"Username '{payload.username}' is already taken.")

    user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    await db.flush()  # populate id without committing (session commit happens in get_db)
    await db.refresh(user)
    return user


async def update_user(
    db: AsyncSession, user_id: uuid.UUID, payload: UserUpdate
) -> User:
    user = await get_active_user(db, user_id)
    update_data = payload.model_dump(exclude_unset=True)

    if "username" in update_data:
        duplicate = await db.execute(
            select(User).where(
                User.username == update_data["username"],
                User.id != user_id,
            )
        )
        if duplicate.scalar_one_or_none():
            raise ConflictError(f"Username '{update_data['username']}' is already taken.")

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.flush()
    await db.refresh(user)
    return user


async def list_users(
    db: AsyncSession, skip: int = 0, limit: int = 20
) -> tuple[int, list[User]]:
    base_query = select(User).where(User.is_deleted.is_(False))

    total_result = await db.execute(
        select(func.count()).select_from(base_query.subquery())
    )
    total = total_result.scalar_one()

    result = await db.execute(
        base_query.order_by(User.created_at.desc()).offset(skip).limit(limit)
    )
    return total, list(result.scalars().all())


async def soft_delete_user(db: AsyncSession, user_id: uuid.UUID) -> None:
    user = await get_active_user(db, user_id)
    user.is_deleted = True
    user.is_active = False
    await db.flush()


async def ensure_admin_exists(db: AsyncSession) -> None:
    """
    Seed a default admin user if no users are present.
    Called once on application startup.
    """
    from app.config.settings import get_settings

    settings = get_settings()
    result = await db.execute(select(func.count()).select_from(User))
    count = result.scalar_one()
    if count == 0:
        await create_user(
            db,
            UserCreate(
                email=settings.FIRST_ADMIN_EMAIL,
                username=settings.FIRST_ADMIN_USERNAME,
                password=settings.FIRST_ADMIN_PASSWORD,
                role=UserRole.ADMIN,
            ),
        )
