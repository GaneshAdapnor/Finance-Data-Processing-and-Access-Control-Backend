"""
Test configuration using an in-memory SQLite database via aiosqlite.

Key decisions:
- SQLite is only used for testing; production uses PostgreSQL.
- Each test gets a fresh DB via function-scoped fixtures.
- The app's get_db dependency is overridden to use the test session.
- The rate limiter is disabled so login calls don't hit the 10/min cap.
"""

from typing import AsyncGenerator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import hash_password
from app.db.session import get_db
from app.main import app
from app.models.base import Base
from app.models.user import User, UserRole
from app.middleware.rate_limit import limiter

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )
    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    # Disable rate limiting for tests
    limiter.enabled = False
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
    limiter.enabled = True
    app.dependency_overrides.clear()


# ── Helper fixtures ───────────────────────────────────────────────────────────

async def _create_user(db: AsyncSession, role: UserRole, suffix: str = "") -> User:
    user = User(
        email=f"{role.value}{suffix}@test.com",
        username=f"{role.value}_user{suffix}",
        hashed_password=hash_password("Test@12345"),
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _get_token(client: AsyncClient, email: str) -> str:
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "Test@12345"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest_asyncio.fixture
async def admin_user(db_session: AsyncSession) -> User:
    return await _create_user(db_session, UserRole.ADMIN)


@pytest_asyncio.fixture
async def analyst_user(db_session: AsyncSession) -> User:
    return await _create_user(db_session, UserRole.ANALYST)


@pytest_asyncio.fixture
async def viewer_user(db_session: AsyncSession) -> User:
    return await _create_user(db_session, UserRole.VIEWER)


@pytest_asyncio.fixture
async def admin_token(client: AsyncClient, admin_user: User) -> str:
    return await _get_token(client, admin_user.email)


@pytest_asyncio.fixture
async def analyst_token(client: AsyncClient, analyst_user: User) -> str:
    return await _get_token(client, analyst_user.email)


@pytest_asyncio.fixture
async def viewer_token(client: AsyncClient, viewer_user: User) -> str:
    return await _get_token(client, viewer_user.email)
