
import pytest_asyncio
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import get_session
from app.api.deps import get_current_user
from app.models import Base, User
from app.repos.rental import _idempotency_records


@pytest_asyncio.fixture
async def test_database():
    _idempotency_records.clear()

    engine = create_async_engine(
        "sqlite+aiosqlite://",
        poolclass=StaticPool,
    )

    @event.listens_for(engine.sync_engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSession = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    state = {"user": None}

    async def reset_database():
        _idempotency_records.clear()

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
        await engine.dispose()
