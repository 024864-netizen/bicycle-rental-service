
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.api.deps import get_current_user
from app.models.user import User


@pytest_asyncio.fixture
async def client(test_database):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


async def create_rental(client):
    suffix = uuid4().hex[:8]

    customer = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "Access Test",
            "email": f"access-{suffix}@example.com",
            "phone": "+48123456789",
        },
    )
    assert customer.status_code == 201, customer.text

    bicycle = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Trek",
            "model": f"Access-{suffix}",
            "year": 2024,
            "price_per_day": 500,
        },
    )
    assert bicycle.status_code == 201, bicycle.text

    rental = await client.post(
        "/api/v1/rentals/",
        headers={
            "Idempotency-Key": uuid4().hex,
            "x-api-key": "lab02-secret-key",
        },
        json={
            "bicycle_id": bicycle.json()["id"],
            "customer_id": customer.json()["id"],
            "start_date": "2026-12-20T10:00:00",
            "end_date": "2026-12-22T10:00:00",
        },
    )
    assert rental.status_code == 201, rental.text

    return rental.json()["id"]


@pytest.mark.asyncio
async def test_owner_can_get_own_rental(client):
    rental_id = await create_rental(client)

    response = await client.get(f"/api/v1/rentals/{rental_id}")

    assert response.status_code == 200
    assert response.json()["id"] == rental_id


@pytest.mark.asyncio
async def test_other_user_cannot_get_rental(client):
    rental_id = await create_rental(client)

    other_user = User(
        id=999,
        email="other@example.com",
        pw_hash="test-hash",
        role="user",
        is_active=True,
    )

    async def override_user():
        return other_user

    app.dependency_overrides[get_current_user] = override_user

    try:
        response = await client.get(f"/api/v1/rentals/{rental_id}")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.pop(get_current_user, None)


@pytest.mark.asyncio
async def test_staff_can_get_another_users_rental(client):
    rental_id = await create_rental(client)

    staff_user = User(
        id=999,
        email="staff@example.com",
        pw_hash="test-hash",
        role="staff",
        is_active=True,
    )

    async def override_user():
        return staff_user

    app.dependency_overrides[get_current_user] = override_user

    try:
        response = await client.get(f"/api/v1/rentals/{rental_id}")
        assert response.status_code == 200
        assert response.json()["id"] == rental_id
    finally:
        app.dependency_overrides.pop(get_current_user, None)
