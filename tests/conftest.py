
import os

import pytest_asyncio
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.main import app
from app.core.database import get_session
from app.api.deps import get_current_user
from app.models import Base, User
from app.repos.rental import _idempotency_records, _deleted_rentals


load_dotenv()


@pytest_asyncio.fixture
async def test_database():
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError("TEST_DATABASE_URL не задан в .env")

    database_name = make_url(database_url).database

    if database_name != "lib_test":
        raise RuntimeError(
            "Тесты разрешено запускать только на базе lib_test"
        )

    engine = create_async_engine(
        database_url,
        echo=False,
        pool_pre_ping=True,
    )

    TestingSession = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    state = {"user": None}

    async def reset_database():
        _idempotency_records.clear()
        _deleted_rentals.clear()

        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
            await connection.run_sync(Base.metadata.create_all)

        async with TestingSession() as session:
            test_user = User(
                email="test-user@example.com",
                pw_hash="test-password-hash",
                role="user",
                is_active=True,
            )
            session.add(test_user)
            await session.commit()
            await session.refresh(test_user)
            state["user"] = test_user

        return test_user

    async def override_get_session():
        async with TestingSession() as session:
            async with session.begin():
                yield session

    async def override_get_current_user():
        return state["user"]

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_current_user] = override_get_current_user

    try:
        await reset_database()
        yield reset_database
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_current_user, None)
        _idempotency_records.clear()
        _deleted_rentals.clear()
        await engine.dispose()
