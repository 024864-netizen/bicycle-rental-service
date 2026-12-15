from datetime import datetime, timezone

from fastapi.testclient import TestClient

import app.main as main


client = TestClient(main.app)


def test_v1_deprecation_headers(monkeypatch):
    monkeypatch.setattr(
        main,
        "V1_SUNSET",
        datetime(2099, 1, 15, tzinfo=timezone.utc),
    )

    response = client.get("/api/v1/bicycles/__versioning_test__")

    assert response.headers["Deprecation"] == "true"
    assert response.headers["Sunset"] == "Thu, 15 Jan 2099 00:00:00 GMT"


def test_v1_returns_410_after_sunset(monkeypatch):
    monkeypatch.setattr(
        main,
        "V1_SUNSET",
        datetime(2020, 1, 1, tzinfo=timezone.utc),
    )

    response = client.get("/api/v1/bicycles/")

    assert response.status_code == 410
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "API_VERSION_SUNSET"
    assert response.json()["successor"] == "/api/v2/bicycles"
