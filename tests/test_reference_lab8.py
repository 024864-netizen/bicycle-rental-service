
import httpx
import pytest
import pytest_asyncio

from httpx import ASGITransport, AsyncClient

from app.main import app
from app.services.reference import get_reference_client


class SuccessfulReferenceClient:
    async def validate(self, code: str) -> bool:
        return True


class TimeoutReferenceClient:
    async def validate(self, code: str) -> bool:
        raise httpx.ReadTimeout("Reference service timeout")


@pytest_asyncio.fixture
async def client(test_database):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_reference_validation_success(client):
    app.dependency_overrides[get_reference_client] = (
        lambda: SuccessfulReferenceClient()
    )

    try:
        response = await client.get(
            "/api/v1/reference-codes/ABC123/validate"
        )

        assert response.status_code == 200
        assert response.json() == {
            "code": "ABC123",
            "valid": True,
        }
    finally:
        app.dependency_overrides.pop(get_reference_client, None)


@pytest.mark.asyncio
async def test_reference_service_timeout_returns_503(client):
    app.dependency_overrides[get_reference_client] = (
        lambda: TimeoutReferenceClient()
    )

    try:
        response = await client.get(
            "/api/v1/reference-codes/ABC123/validate"
        )

        assert response.status_code == 503
        assert response.headers["Retry-After"] == "30"
        assert response.headers["content-type"].startswith(
            "application/problem+json"
        )

        body = response.json()

        assert body["status"] == 503
        assert body["code"] == "REFERENCE_SERVICE_TIMEOUT"
        assert body["title"] == "Reference service unavailable"
        assert body["detail"] == (
            "The reference service did not respond in time."
        )
    finally:
        app.dependency_overrides.pop(get_reference_client, None)
