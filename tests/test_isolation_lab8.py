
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


async def create_bicycle(client, model):
    response = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Trek",
            "model": model,
            "year": 2024,
            "price_per_day": 500,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.asyncio
async def test_database_isolation_first(client):
    bicycle = await create_bicycle(client, "Isolation First")
    assert bicycle["id"] == 1


@pytest.mark.asyncio
async def test_database_isolation_second(client):
    bicycle = await create_bicycle(client, "Isolation Second")
    assert bicycle["id"] == 1
