
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.repos.rental import _idempotency_records, _deleted_rentals


@pytest_asyncio.fixture
async def client(test_database):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture(autouse=True)
def clear_rental_state():
    _idempotency_records.clear()
    _deleted_rentals.clear()
    yield
    _idempotency_records.clear()
    _deleted_rentals.clear()


async def create_test_data(client):
    suffix = uuid4().hex[:8]

    customer_response = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "Test Customer",
            "email": f"test-{suffix}@example.com",
            "phone": "+48123456789",
        },
    )
    assert customer_response.status_code == 201, customer_response.text

    bicycle_response = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Trek",
            "model": f"Test-{suffix}",
            "year": 2024,
            "price_per_day": 500,
        },
    )
    assert bicycle_response.status_code == 201, bicycle_response.text

    return customer_response.json(), bicycle_response.json()


async def create_test_rental(client):
    customer, bicycle = await create_test_data(client)

    response = await client.post(
        "/api/v1/rentals/",
        headers={
            "Idempotency-Key": uuid4().hex,
            "x-api-key": "lab02-secret-key",
        },
        json={
            "bicycle_id": bicycle["id"],
            "customer_id": customer["id"],
            "start_date": "2026-12-20T10:00:00",
            "end_date": "2026-12-22T10:00:00",
        },
    )

    assert response.status_code == 201, response.text
    return response, customer, bicycle


@pytest.mark.asyncio
async def test_create_rental_returns_expected_fields(client):
    response, _, _ = await create_test_rental(client)

    assert response.status_code == 201
    assert set(response.json()) == {
        "id",
        "bicycle_id",
        "customer_id",
        "start_date",
        "end_date",
    }
    assert response.headers["location"] == (
        f"/api/v1/rentals/{response.json()['id']}"
    )
    assert response.headers.get("x-request-id")
    assert response.headers.get("x-process-time")


@pytest.mark.asyncio
async def test_get_created_rental(client):
    created, _, _ = await create_test_rental(client)
    rental_id = created.json()["id"]

    response = await client.get(f"/api/v1/rentals/{rental_id}")

    assert response.status_code == 200
    assert response.json()["id"] == rental_id
    assert response.json()["bicycle_id"] == created.json()["bicycle_id"]


@pytest.mark.asyncio
async def test_list_rentals_contains_created_rental(client):
    created, _, _ = await create_test_rental(client)

    response = await client.get("/api/v1/rentals/")

    assert response.status_code == 200
    assert any(
        item["id"] == created.json()["id"]
        for item in response.json()
    )


@pytest.mark.asyncio
async def test_update_rental_sets_end_date(client):
    created, _, _ = await create_test_rental(client)
    rental_id = created.json()["id"]

    response = await client.patch(
        f"/api/v1/rentals/{rental_id}",
        json={"end_date": "2026-12-23T10:00:00"},
    )

    assert response.status_code == 200
    assert response.json()["end_date"].startswith("2026-12-23")


@pytest.mark.asyncio
async def test_delete_rental_twice_is_idempotent(client):
    created, _, _ = await create_test_rental(client)
    rental_id = created.json()["id"]

    first = await client.delete(f"/api/v1/rentals/{rental_id}")
    second = await client.delete(f"/api/v1/rentals/{rental_id}")

    assert first.status_code == 204
    assert first.content == b""
    assert second.status_code == 204
    assert second.content == b""


@pytest.mark.asyncio
async def test_rental_with_invalid_dates_returns_422(client):
    customer, bicycle = await create_test_data(client)

    response = await client.post(
        "/api/v1/rentals/",
        headers={
            "Idempotency-Key": uuid4().hex,
            "x-api-key": "lab02-secret-key",
        },
        json={
            "bicycle_id": bicycle["id"],
            "customer_id": customer["id"],
            "start_date": "2026-12-22T10:00:00",
            "end_date": "2026-12-20T10:00:00",
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["title"] == "Validation error"
    assert body["status"] == 422


@pytest.mark.asyncio
async def test_rental_with_missing_bicycle_returns_conflict(client):
    customer, _ = await create_test_data(client)

    response = await client.post(
        "/api/v1/rentals/",
        headers={
            "Idempotency-Key": uuid4().hex,
            "x-api-key": "lab02-secret-key",
        },
        json={
            "bicycle_id": 999999,
            "customer_id": customer["id"],
            "start_date": "2026-12-20T10:00:00",
            "end_date": "2026-12-22T10:00:00",
        },
    )

    assert response.status_code == 409
