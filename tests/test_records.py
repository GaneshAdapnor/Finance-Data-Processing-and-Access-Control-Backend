from datetime import date

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import UserRole
from tests.conftest import _create_user


@pytest.mark.asyncio
async def test_analyst_can_create_record(client: AsyncClient, analyst_token: str):
    resp = await client.post(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {analyst_token}"},
        json={
            "amount": "1500.00",
            "type": "income",
            "category": "Salary",
            "date": str(date.today()),
            "notes": "Monthly salary",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["category"] == "Salary"
    assert data["type"] == "income"


@pytest.mark.asyncio
async def test_viewer_cannot_create_record(client: AsyncClient, viewer_token: str):
    resp = await client.post(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {viewer_token}"},
        json={
            "amount": "100.00",
            "type": "expense",
            "category": "Food",
            "date": str(date.today()),
        },
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_list_records_returns_only_own(
    client: AsyncClient,
    db_session: AsyncSession,
    analyst_token: str,
):
    # Create another analyst whose records should NOT appear
    other = await _create_user(db_session, UserRole.ANALYST, suffix="2")

    resp = await client.post(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {analyst_token}"},
        json={
            "amount": "500.00",
            "type": "expense",
            "category": "Office",
            "date": str(date.today()),
        },
    )
    assert resp.status_code == 201

    resp = await client.get(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    # Should only see own record, not the other analyst's
    assert data["total"] == 1


@pytest.mark.asyncio
async def test_filter_by_type(client: AsyncClient, analyst_token: str):
    for rec in [
        {"amount": "100", "type": "income", "category": "A", "date": str(date.today())},
        {"amount": "200", "type": "expense", "category": "B", "date": str(date.today())},
        {"amount": "300", "type": "income", "category": "C", "date": str(date.today())},
    ]:
        await client.post(
            "/api/v1/records/",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json=rec,
        )

    resp = await client.get(
        "/api/v1/records/?type=income",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert all(r["type"] == "income" for r in data["items"])


@pytest.mark.asyncio
async def test_soft_delete(client: AsyncClient, admin_token: str):
    create_resp = await client.post(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "amount": "999.99",
            "type": "expense",
            "category": "Test",
            "date": str(date.today()),
        },
    )
    assert create_resp.status_code == 201
    record_id = create_resp.json()["id"]

    del_resp = await client.delete(
        f"/api/v1/records/{record_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert del_resp.status_code == 204

    get_resp = await client.get(
        f"/api/v1/records/{record_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_invalid_amount_rejected(client: AsyncClient, analyst_token: str):
    resp = await client.post(
        "/api/v1/records/",
        headers={"Authorization": f"Bearer {analyst_token}"},
        json={"amount": "-50", "type": "expense", "category": "X", "date": str(date.today())},
    )
    assert resp.status_code == 422
