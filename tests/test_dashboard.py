from datetime import date

import pytest
from httpx import AsyncClient


async def _seed_records(client: AsyncClient, token: str):
    records = [
        {"amount": "5000.00", "type": "income", "category": "Salary", "date": str(date.today())},
        {"amount": "1200.00", "type": "expense", "category": "Rent", "date": str(date.today())},
        {"amount": "300.00", "type": "expense", "category": "Food", "date": str(date.today())},
        {"amount": "800.00", "type": "income", "category": "Freelance", "date": str(date.today())},
    ]
    for rec in records:
        await client.post(
            "/api/v1/records/",
            headers={"Authorization": f"Bearer {token}"},
            json=rec,
        )


@pytest.mark.asyncio
async def test_summary(client: AsyncClient, analyst_token: str):
    await _seed_records(client, analyst_token)

    resp = await client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert float(data["total_income"]) == 5800.0
    assert float(data["total_expenses"]) == 1500.0
    assert float(data["net_balance"]) == 4300.0
    assert data["total_records"] == 4


@pytest.mark.asyncio
async def test_viewer_can_see_summary(client: AsyncClient, viewer_token: str):
    resp = await client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_viewer_cannot_see_analytics(client: AsyncClient, viewer_token: str):
    resp = await client.get(
        "/api/v1/dashboard/analytics",
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_category_totals(client: AsyncClient, analyst_token: str):
    await _seed_records(client, analyst_token)

    resp = await client.get(
        "/api/v1/dashboard/categories",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert resp.status_code == 200
    categories = {item["category"]: item for item in resp.json()}
    assert "Salary" in categories
    assert "Rent" in categories
    assert float(categories["Salary"]["total"]) == 5000.0


@pytest.mark.asyncio
async def test_recent_transactions(client: AsyncClient, analyst_token: str):
    await _seed_records(client, analyst_token)

    resp = await client.get(
        "/api/v1/dashboard/recent?limit=2",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert resp.status_code == 200
    assert len(resp.json()) == 2
