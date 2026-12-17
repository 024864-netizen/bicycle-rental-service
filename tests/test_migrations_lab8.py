
import asyncio
import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url


@pytest.mark.migration
@pytest.mark.asyncio
async def test_migrations_upgrade_and_check():
    database_url = os.getenv("MIGRATION_DATABASE_URL")

    assert database_url, (
        "Set MIGRATION_DATABASE_URL to the separate lib_migr_test database."
    )

    database_name = make_url(database_url).database
    assert database_name == "lib_migr_test", (
        "Migrations must run only against lib_migr_test."
    )

    config = Config("alembic.ini")
    config.set_main_option(
        "sqlalchemy.url",
        database_url.replace("%", "%%"),
    )

    await asyncio.to_thread(command.upgrade, config, "head")
    await asyncio.to_thread(command.check, config)
