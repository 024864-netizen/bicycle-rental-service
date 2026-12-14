
import pytest
import pytest_asyncio

from httpx import ASGITransport, AsyncClient

from app.main import app
from app.api.deps import (
    get_user_repo,
    get_refresh_token_repo,
    get_rental_repo,
)
from app.core.security import verify_password
from app.core.tokens import decode_token
from app.models.user import User


class FakeUserRepo:
    def __init__(self):
        self.users = {}
        self.next_id = 1

    async def get_by_email(self, email):
        for user in self.users.values():
            if user.email == email:
                return user
        return None

    async def get_by_id(self, user_id):
        return self.users.get(user_id)

    async def create(self, email, password_hash):
        user = User(
            id=self.next_id,
            email=email,
            pw_hash=password_hash,
            role="user",
            is_active=True,
        )
        self.users[self.next_id] = user
        self.next_id += 1
        return user


class FakeRefreshTokenRepo:
    def __init__(self):
        self.tokens = {}

    async def create(self, **kwargs):
        self.tokens[kwargs["token_hash"]] = kwargs

    async def get_by_hash(self, token_hash):
        return self.tokens.get(token_hash)

    async def revoke_family(self, family_id):
        for token in self.tokens.values():
            if token["family_id"] == family_id:
                token["revoked"] = True


class FakeRentalRepo:
    def __init__(self):
        self.rentals = []

    async def list(self, user_id=None, is_staff=False):
        if is_staff:
            return self.rentals
        return [r for r in self.rentals if r.user_id == user_id]

    async def get(self, rental_id, user_id=None, is_staff=False):
        for rental in self.rentals:
            if rental.id == rental_id:
                if is_staff or rental.user_id == user_id:
                    return rental
        return None

    async def update(self, rental_id, data, user_id=None, is_staff=False):
        rental = await self.get(rental_id, user_id, is_staff)
        if rental is None:
            return None
        for key, value in data.items():
            setattr(rental, key, value)
        return rental

    async def delete(self, rental_id, user_id=None, is_staff=False):
        rental = await self.get(rental_id, user_id, is_staff)
        if rental is None:
            return False
        self.rentals.remove(rental)
        return True


@pytest.fixture
def repositories():
    users = FakeUserRepo()
    refresh = FakeRefreshTokenRepo()
    rentals = FakeRentalRepo()

    app.dependency_overrides[get_user_repo] = lambda: users
    app.dependency_overrides[get_refresh_token_repo] = lambda: refresh
    app.dependency_overrides[get_rental_repo] = lambda: rentals

    yield users, refresh, rentals

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client(repositories):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


async def register_and_login(client, email):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 201

    response = await client.post(
        "/api/v1/auth/token",
        data={
            "username": email,
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 200
    return response.json()


@pytest.mark.asyncio
async def test_register_and_password_hash(client, repositories):
    users, _, _ = repositories

    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "one@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 201
    user = users.users[1]
    assert user.pw_hash != "TestPassword123!"
    assert verify_password("TestPassword123!", user.pw_hash)
    assert "pw_hash" not in response.json()


@pytest.mark.asyncio
async def test_login_returns_access_and_refresh_tokens(client):
    tokens = await register_and_login(client, "login@example.com")

    assert tokens["token_type"] == "bearer"
    assert tokens["expires_in"] == 900
    assert tokens["access_token"]
    assert tokens["refresh_token"]

    claims = decode_token(tokens["access_token"])
    assert claims["sub"] == "1"
    assert claims["typ"] == "access"


@pytest.mark.asyncio
async def test_wrong_password_is_rejected(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrong@example.com",
            "password": "TestPassword123!",
        },
    )

    response = await client.post(
        "/api/v1/auth/token",
        data={
            "username": "wrong@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_authentication(client):
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_current_user(client):
    tokens = await register_and_login(client, "me@example.com")

    response = await client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"


@pytest.mark.asyncio
async def test_rentals_require_authentication(client):
    response = await client.get("/api/v1/rentals/")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_user_sees_only_own_rentals(client, repositories):
    users, _, rentals = repositories

    first = await register_and_login(client, "first@example.com")
    second = await register_and_login(client, "second@example.com")

    rentals.rentals.extend([
        type("Rental", (), {
            "id": 1, "user_id": 1,
            "bicycle_id": 1, "customer_id": 1,
            "start_date": "2026-12-14T10:00:00",
            "end_date": None,
        })(),
        type("Rental", (), {
            "id": 2, "user_id": 2,
            "bicycle_id": 2, "customer_id": 2,
            "start_date": "2026-12-14T10:00:00",
            "end_date": None,
        })(),
    ])

    response = await client.get(
        "/api/v1/rentals/",
        headers={
            "Authorization": f"Bearer {first['access_token']}"
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 1


@pytest.mark.asyncio
async def test_user_cannot_read_another_users_rental(client, repositories):
    _, _, rentals = repositories
    tokens = await register_and_login(client, "reader@example.com")

    rentals.rentals.append(
        type("Rental", (), {
            "id": 10, "user_id": 999,
            "bicycle_id": 1, "customer_id": 1,
            "start_date": "2026-12-14T10:00:00",
            "end_date": None,
        })()
    )

    response = await client.get(
        "/api/v1/rentals/10",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_update_another_users_rental(client, repositories):
    _, _, rentals = repositories
    tokens = await register_and_login(client, "updater@example.com")

    rentals.rentals.append(
        type("Rental", (), {
            "id": 11, "user_id": 999,
            "bicycle_id": 1, "customer_id": 1,
            "start_date": "2026-12-14T10:00:00",
            "end_date": None,
        })()
    )

    response = await client.patch(
        "/api/v1/rentals/11",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
        json={"end_date": "2026-12-15T10:00:00"},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_delete_another_users_rental(client, repositories):
    _, _, rentals = repositories
    tokens = await register_and_login(client, "deleter@example.com")

    rentals.rentals.append(
        type("Rental", (), {
            "id": 12, "user_id": 999,
            "bicycle_id": 1, "customer_id": 1,
            "start_date": "2026-12-14T10:00:00",
            "end_date": None,
        })()
    )

    response = await client.delete(
        "/api/v1/rentals/12",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 404
    assert len(rentals.rentals) == 1
