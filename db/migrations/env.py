"""How Alembic connects. It runs as the tables' owner, which the server's login is not."""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from db.tables import Base

# Use the log settings in alembic.ini, so each step prints a line such as
# "Running upgrade  -> 0001". Other loggers (the tests', for example) keep working.
if context.config.config_file_name:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

# What --autogenerate compares the database with.
target_metadata = Base.metadata


def database_url() -> str:
    url = os.environ.get("MIGRATION_DATABASE_URL", "")
    if not url:
        raise SystemExit("Set MIGRATION_DATABASE_URL to the owner's postgresql+psycopg:// address.")
    return url


def run_migrations_offline() -> None:
    """Print the SQL instead of running it: alembic upgrade head --sql"""
    context.configure(url=database_url(), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(database_url(), poolclass=pool.NullPool)
    with engine.connect() as connection:
        # Postgres can change tables inside a transaction, so a failed migration leaves nothing
        # half done.
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
