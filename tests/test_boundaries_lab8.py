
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
@pytest.mark.parametrize(
    "field,value,expected",
    [
        ("brand", "T", 422),
        ("brand", "AB", 201),
        ("brand", "A" * 50, 201),
        ("brand", "A" * 51, 422),
        ("model", "", 422),
        ("model", "A", 201),
        ("model", "B" * 50, 201),
        ("model", "B" * 51, 422),
        ("year", 1999, 422),
        ("year", 2000, 201),
        ("year", 2026, 201),
        ("year", 2027, 422),
        ("price_per_day", 0, 422),
        ("price_per_day", 0.01, 201),
        ("price_per_day", 10000, 201),
        ("price_per_day", 10000.01, 422),
    ],
)
async def test_bicycle_field_boundaries(client, field, value, expected):
    payload = {
        "brand": "Trek",
        "model": "Marlin",
        "year": 2024,
        "price_per_day": 500,
    }
    payload[field] = value

    response = await client.post("/api/v1/bicycles/", json=payload)

    assert response.status_code == expected, response.text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "field,value,expected",
    [
        ("full_name", "A", 422),
        ("full_name", "AB", 201),
        ("full_name", "A" * 100, 201),
        ("full_name", "A" * 101, 422),
        ("email", "invalid-email", 422),
        ("email", "a@example.com", 201),
        ("email", "a" * 108 + "@example.com", 201),
        ("email", "a" * 109 + "@example.com", 422),
        ("phone", "123456789", 422),
        ("phone", "1234567890", 201),
        ("phone", "1" * 15, 201),
        ("phone", "1" * 16, 422),
    ],
)
async def test_customer_field_boundaries(client, field, value, expected):
    payload = {
        "full_name": "Test Customer",
        "email": "test@example.com",
        "phone": "+48123456789",
    }
    payload[field] = value

    response = await client.post("/api/v1/customers/", json=payload)

    assert response.status_code == expected, response.text
