"""Alembic environment (Day 13).

URL resolution, in order:

1. ``sqlalchemy.url`` set programmatically on the Alembic config —
   how tests point migrations at a throwaway database.
2. ``DATABASE_URL`` from the environment — the same variable Day-10
   config validates. Migrations deliberately do not import the full
   settings object: they need one variable, not a valid Redis URL and
   JWT secret, to run.

The URL is never written into ``alembic.ini`` (it embeds a password)
and never logged. Async URLs (``postgresql+asyncpg://``) run through
an async engine; sync URLs (SQLite in tests) run synchronously — the
migration scripts themselves are identical either way.
"""

import asyncio
import os
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import Connection, engine_from_config, pool
from sqlalchemy.ext.asyncio import async_engine_from_config

# apps/api is the import root for the API (db.base, config, ...).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db.base import Base
from db.session import normalize_database_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _database_url() -> str:
    configured = config.get_main_option("sqlalchemy.url")
    if configured:
        return configured
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set: migrations read it from the "
            "environment (copy .env.example to .env, or export it). "
            "The URL is never stored in alembic.ini."
        )
    return normalize_database_url(url)


def _is_async(url: str) -> bool:
    return "+asyncpg" in url or "+aiosqlite" in url


def run_migrations_offline() -> None:
    """Emit SQL without a live connection (``alembic upgrade --sql``)."""
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def _do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def _run_async_migrations(url: str) -> None:
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = url
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(_do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    url = _database_url()
    if _is_async(url):
        asyncio.run(_run_async_migrations(url))
        return
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = url
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        _do_run_migrations(connection)
    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
