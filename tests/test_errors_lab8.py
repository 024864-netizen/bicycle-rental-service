
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest_asyncio.fixture
async def client(test_database):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_get_missing_rental_returns_404(client):
    response = await client.get("/api/v1/rentals/999999")

    assert response.status_code == 404
    body = response.json()
    assert body["status"] == 404
    assert body["title"] == "Resource not found"
    assert body["detail"] == "Rental not found"
    assert "type" in body


@pytest.mark.asyncio
async def test_invalid_rental_body_returns_422(client):
    response = await client.post(
        "/api/v1/rentals/",
        headers={"Idempotency-Key": "invalid-body-test"},
        json={
            "bicycle_id": "not-a-number",
            "customer_id": 1,
            "start_date": "not-a-date",
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["status"] == 422
    assert body["title"] == "Validation error"
    assert body["detail"] == "The request contains invalid data."


@pytest.mark.asyncio
async def test_empty_rental_patch_returns_400(client):
    response = await client.patch(
        "/api/v1/rentals/1",
        json={},
    )

    assert response.status_code == 400
    body = response.json()
    assert body["status"] == 400
    assert body["title"] == "HTTP error"
    assert body["detail"] == "Empty request body"


@pytest.mark.asyncio
async def test_rental_without_idempotency_key_returns_422(client):
    response = await client.post(
        "/api/v1/rentals/",
        json={
            "bicycle_id": 1,
            "customer_id": 1,
            "start_date": "2026-12-20T10:00:00",
            "end_date": "2026-12-22T10:00:00",
        },
    )

    assert response.status_code == 422
    assert response.json()["title"] == "Validation error"
