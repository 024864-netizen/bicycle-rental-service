
import uuid
from datetime import datetime, timedelta
import pytest
import httpx
import schemathesis
from fastapi import HTTPException, Request
from hypothesis import HealthCheck, settings
from httpx import ASGITransport

from app.main import app
from app.api.deps import get_current_user

schema = schemathesis.openapi.from_dict(app.openapi())



def normalize_data(value):
    if isinstance(value, dict):
        for key, item in list(value.items()):
            if key.endswith("_id") and isinstance(item, int):
                value[key] = max(1, min(item, 2147483647))
            elif key == "email" and isinstance(item, str):
                value[key] = f"test-{uuid.uuid4().hex[:12]}@example.com"
            else:
                normalize_data(item)

        start = value.get("start_date")
        end = value.get("end_date")

        if isinstance(start, str) and isinstance(end, str):
            start_dt = datetime.fromisoformat(
                start.replace("Z", "+00:00")
            )
            end_dt = datetime.fromisoformat(
                end.replace("Z", "+00:00")
            )

            if end_dt <= start_dt:
                value["end_date"] = (
                    start_dt + timedelta(days=1)
                ).isoformat()

    elif isinstance(value, list):
        for item in value:
            normalize_data(item)



@schema.parametrize()
@settings(
    max_examples=1,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
async def test_api_with_schemathesis(case, test_database):
    test_user = await test_database()
    if case.method.upper() == "POST" and case.path == "/api/v1/rentals/":
        pytest.skip("Rental creation requires prepared domain data")
    async def schemathesis_current_user(request: Request):
        if request.url.path == "/api/v1/auth/me":
            raise HTTPException(status_code=401, detail="Not authenticated")
        return test_user

    app.dependency_overrides[get_current_user] = schemathesis_current_user

    if case.path_parameters:
        normalize_data(case.path_parameters)

    if isinstance(case.body, (dict, list)):
        normalize_data(case.body)

    kwargs = case.as_transport_kwargs()
    headers = dict(kwargs.get("headers") or {})
    headers["x-api-key"] = "lab02-secret-key"
    kwargs["headers"] = headers
    cookies = kwargs.pop("cookies", None)

    if isinstance(kwargs.get("data"), (bytes, str)):
        kwargs["content"] = kwargs.pop("data")

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
        cookies=cookies,
    ) as client:
        response = await client.request(**kwargs)

    assert response.status_code < 500, (
        f"{case.method} {case.path} returned "
        f"{response.status_code}: {response.text}"
    )
