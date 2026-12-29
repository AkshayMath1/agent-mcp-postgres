"""A fresh test database for every run, used through the server's own login.

The tests run in Docker, where TEST_OWNER_URL is set:
  docker compose run --rm --build names-db-tests
"""

import os
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, text

TEST_DB = "names_test"  # Never "names": the tests can't touch your real rows.


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Recreate names_test and migrate it as the owner, then connect as the server's login."""
    # "postgres" here is a spare database every Postgres has, used to create the others.
    admin = create_engine(f"{os.environ['TEST_OWNER_URL']}/postgres", isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {TEST_DB}"))
    admin.dispose()

    os.environ["MIGRATION_DATABASE_URL"] = f"{os.environ['TEST_OWNER_URL']}/{TEST_DB}"
    command.upgrade(Config("alembic.ini"), "head")

    engine = create_engine(f"{os.environ['TEST_APP_URL']}/{TEST_DB}")
    yield engine
    engine.dispose()
