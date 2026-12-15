
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.api.deps import get_bicycle_repo
from app.repos.bicycle import BicycleRepo
from app.repos import store


@pytest.fixture(autouse=True)
def clear_store():
    store.bicycles.clear()
    store.customers.clear()
    store.rentals.clear()
    store.rental_id_counter = 0
    store.idempotency_keys.clear()
    store.counters.update(bicycle=0, customer=0, rental=0)
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()

import pytest_asyncio


@pytest_asyncio.fixture
async def client(test_database):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac

@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200

@pytest.mark.asyncio
async def test_create_bicycle(client):
    import uuid

    unique_model = f"Marlin-{uuid.uuid4().hex[:8]}"

    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek",
        "model": unique_model,
        "year": 2024,
        "price_per_day": 500
    })

    assert response.status_code == 201
    assert response.json()["model"] == unique_model
@pytest.mark.asyncio
async def test_bicycle_no_internal_fields(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    assert "password" not in response.json()


@pytest.mark.asyncio
async def test_bicycle_invalid_year(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 1990, "price_per_day": 500
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_extra_field(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500,
        "unknown": "value"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_not_found(client):
    response = await client.get("/api/v1/bicycles/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_bicycle(client):
    import uuid

    unique_model = f"Marlin-{uuid.uuid4().hex[:8]}"

    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek",
        "model": unique_model,
        "year": 2024,
        "price_per_day": 500
    })

    assert created.status_code == 201, created.text
    bicycle_id = created.json()["id"]

    response = await client.delete(f"/api/v1/bicycles/{bicycle_id}")

    assert response.status_code in (200, 204)



@pytest.mark.asyncio
async def test_patch_preserves_fields(client):
    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    bicycle_id = created.json()["id"]
    response = await client.patch(
        f"/api/v1/bicycles/{bicycle_id}",
        json={"price_per_day": 600}
    )
    assert response.status_code == 200
    assert response.json()["brand"] == "Trek"
    assert response.json()["price_per_day"] == 600


@pytest.mark.asyncio
async def test_empty_patch(client):
    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    response = await client.patch(
        f"/api/v1/bicycles/{created.json()['id']}",
        json={}
    )
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_list_bicycles(client):
    response = await client.get("/api/v1/bicycles/")

    assert response.status_code == 200
    assert response.json() == {
        "items": [],
        "total": 0,
        "limit": 20,
        "offset": 0,
    }


@pytest.mark.asyncio
async def test_pagination_limit_validation(client):
    response = await client.get("/api/v1/bicycles/?limit=0")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_response_model(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    assert set(response.json()) == {
    "id", "brand", "model", "year",
    "price_per_day", "is_available", "description"
}

@pytest.mark.asyncio
async def test_duplicate_bicycle_returns_409(client):
    bicycle = {
        "brand": "Trek",
        "model": "Marlin",
        "year": 2024,
        "price_per_day": 500,
    }

    first = await client.post("/api/v1/bicycles/", json=bicycle)
    second = await client.post("/api/v1/bicycles/", json=bicycle)

    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.asyncio
async def test_delete_customer_with_rentals_returns_409(client):
    customer_response = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "Р†РІР°РЅ РџРµС‚СЂРµРЅРєРѕ",
            "email": "ivan@example.com",
            "phone": "+380501234567",
        },
    )
    assert customer_response.status_code == 201
    customer_id = customer_response.json()["id"]

    bicycle_response = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Trek",
            "model": "Marlin",
            "year": 2024,
            "price_per_day": 500,
        },
    )
    assert bicycle_response.status_code == 201
    bicycle_id = bicycle_response.json()["id"]

    rental_response = await client.post(
        "/api/v1/rentals/",
        headers={
            "x-api-key": "lab02-secret-key",
            "Idempotency-Key": "test-rental-customer-conflict",
        },
        json={
            "bicycle_id": bicycle_id,
            "customer_id": customer_id,
            "start_date": "2026-12-14T10:00:00",
            "end_date": "2026-12-15T10:00:00",
        },
    )
    assert rental_response.status_code == 201

    response = await client.delete(
        f"/api/v1/customers/{customer_id}"
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_rental_creation_is_idempotent(client):
    customer = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "РћР»РµРЅР° РљРѕРІР°Р»СЊ",
            "email": "olena@example.com",
            "phone": "+380501234567",
        },
    )
    bicycle = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Giant",
            "model": "Escape",
            "year": 2024,
            "price_per_day": 400,
        },
    )

    assert customer.status_code == 201
    assert bicycle.status_code == 201

    payload = {
        "bicycle_id": bicycle.json()["id"],
        "customer_id": customer.json()["id"],
        "start_date": "2026-12-14T10:00:00",
        "end_date": "2026-12-15T10:00:00",
    }
    headers = {
        "x-api-key": "lab02-secret-key",
        "Idempotency-Key": "rental-idempotency-test",
    }

    first = await client.post(
        "/api/v1/rentals/",
        json=payload,
        headers=headers,
    )
    second = await client.post(
        "/api/v1/rentals/",
        json=payload,
        headers=headers,
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == second.json()["id"]

    rentals = await client.get("/api/v1/rentals/")
    assert len(rentals.json()) == 1


@pytest.mark.asyncio
async def test_list_rentals_by_bicycle(client):
    customer = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "РњР°СЂС–СЏ Р†РІР°РЅРµРЅРєРѕ",
            "email": "maria@example.com",
            "phone": "+380501234567",
        },
    )

    bicycle = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Giant",
            "model": "Escape",
            "year": 2024,
            "price_per_day": 400,
        },
    )

    assert customer.status_code == 201
    assert bicycle.status_code == 201

    rental = await client.post(
        "/api/v1/rentals/",
        headers={
            "x-api-key": "lab02-secret-key",
            "Idempotency-Key": "nested-route-test",
        },
        json={
            "bicycle_id": bicycle.json()["id"],
            "customer_id": customer.json()["id"],
            "start_date": "2026-12-14T10:00:00",
            "end_date": "2026-12-15T10:00:00",
        },
    )

    assert rental.status_code == 201

    response = await client.get(
        f"/api/v1/bicycles/{bicycle.json()['id']}/rentals"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == rental.json()["id"]


@pytest.mark.asyncio
async def test_bicycle_filters(client):
    await client.post("/api/v1/bicycles/", json={
        "brand": "Trek",
        "model": "Marlin",
        "year": 2024,
        "price_per_day": 500,
        "is_available": True,
    })

    await client.post("/api/v1/bicycles/", json={
        "brand": "Giant",
        "model": "Escape",
        "year": 2023,
        "price_per_day": 400,
        "is_available": False,
    })

    response = await client.get(
        "/api/v1/bicycles/?brand=trek&is_available=true"
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["brand"] == "Trek"

@pytest.mark.asyncio
async def test_bicycle_sorting(client):
    await client.post("/api/v1/bicycles/", json={
        "brand": "Trek",
        "model": "Marlin",
        "year": 2024,
        "price_per_day": 500,
    })

    await client.post("/api/v1/bicycles/", json={
        "brand": "Giant",
        "model": "Escape",
        "year": 2023,
        "price_per_day": 400,
    })

    response = await client.get(
        "/api/v1/bicycles/?sort=brand"
    )

    assert response.status_code == 200
    brands = [item["brand"] for item in response.json()["items"]]
    assert brands == ["Giant", "Trek"]

    @pytest.mark.asyncio
    async def test_invalid_sort_returns_422(client):
        response = await client.get(
            "/api/v1/bicycles/?sort=unknown"
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_limit_upper_bound_returns_422(client):
        response = await client.get(
            "/api/v1/bicycles/?limit=1000000"
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_limit_one_returns_one_item(client):
        for brand in ["Trek", "Giant"]:
            await client.post("/api/v1/bicycles/", json={
                "brand": brand,
                "model": "Test",
                "year": 2024,
                "price_per_day": 500,
            })

        response = await client.get(
            "/api/v1/bicycles/?limit=1"
        )

        assert response.status_code == 200
        assert len(response.json()["items"]) == 1
        assert response.json()["total"] == 2


@pytest.mark.asyncio
async def test_delete_rental_is_idempotent(client):
    customer = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "РћР»РµРі РњРµР»СЊРЅРёРє",
            "email": "oleh@example.com",
            "phone": "+380501234567",
        },
    )

    bicycle = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Cube",
            "model": "Aim",
            "year": 2024,
            "price_per_day": 450,
        },
    )

    rental = await client.post(
        "/api/v1/rentals/",
        headers={
            "x-api-key": "lab02-secret-key",
            "Idempotency-Key": "delete-rental-test",
        },
        json={
            "bicycle_id": bicycle.json()["id"],
            "customer_id": customer.json()["id"],
            "start_date": "2026-12-14T10:00:00",
            "end_date": "2026-12-15T10:00:00",
        },
    )

    rental_id = rental.json()["id"]
    headers = {"x-api-key": "lab02-secret-key"}

    first = await client.delete(
        f"/api/v1/rentals/{rental_id}",
        headers=headers,
    )
    second = await client.delete(
        f"/api/v1/rentals/{rental_id}",
        headers=headers,
    )

    assert first.status_code == 204
    assert first.content == b""
    assert second.status_code == 204
    assert second.content == b""

@pytest.mark.asyncio
async def test_rental_idempotency_key_with_different_data_returns_409(client):
    customer = await client.post(
        "/api/v1/customers/",
        json={
            "full_name": "РћР»РµРі РњРµР»СЊРЅРёРє",
            "email": "oleh@example.com",
            "phone": "+380501234567",
        },
    )

    bicycle = await client.post(
        "/api/v1/bicycles/",
        json={
            "brand": "Cube",
            "model": "Aim",
            "year": 2024,
            "price_per_day": 450,
        },
    )

    headers = {
        "x-api-key": "lab02-secret-key",
        "Idempotency-Key": "same-key-different-data",
    }

    first = await client.post(
        "/api/v1/rentals/",
        headers=headers,
        json={
            "bicycle_id": bicycle.json()["id"],
            "customer_id": customer.json()["id"],
            "start_date": "2026-12-14T10:00:00",
            "end_date": "2026-12-15T10:00:00",
        },
    )

    second = await client.post(
        "/api/v1/rentals/",
        headers=headers,
        json={
            "bicycle_id": bicycle.json()["id"],
            "customer_id": customer.json()["id"],
            "start_date": "2026-12-16T10:00:00",
            "end_date": "2026-12-17T10:00:00",
        },
    )

    assert first.status_code == 201
    assert second.status_code == 409
