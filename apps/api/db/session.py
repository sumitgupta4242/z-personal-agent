"""Async engine/session factory (Day 13).

One place creates engines and sessions, so pool behaviour and
transaction boundaries are decided once:

- ``create_db_engine`` normalises the URL to the async driver and
  enables ``pool_pre_ping`` — a connection killed by a Postgres
  restart is detected and replaced instead of failing the first
  request after the restart.
- ``create_session_factory`` sets ``expire_on_commit=False``: after a
  commit, already-loaded attributes stay readable. In an async API the
  alternative (lazy refresh on attribute access) raises
  ``MissingGreenlet`` outside a greenlet context, so expiring on
  commit is a footgun, not a freshness guarantee.
- ``session_scope`` is the explicit transaction boundary: commit on
  success, rollback on any exception, always close. Callers never
  commit ad hoc inside a request handler.

The database URL arrives as a plain string argument (the caller passes
``settings.database_url.get_secret_value()`` from Day-10 config); this
module never reads the environment and never logs the URL — it embeds
a password.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def normalize_database_url(database_url: str) -> str:
    """Return ``database_url`` with an async driver selected.

    Compose/hosting providers hand out ``postgresql://`` (sync driver
    implied); the API is async end to end, so rewrite the scheme to
    ``postgresql+asyncpg://``. URLs that already name a driver
    (``postgresql+asyncpg://``, ``sqlite+aiosqlite://`` in tests) pass
    through unchanged.
    """
    if database_url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + database_url.removeprefix("postgresql://")
    if database_url.startswith("postgres://"):
        return "postgresql+asyncpg://" + database_url.removeprefix("postgres://")
    return database_url


def create_db_engine(database_url: str) -> AsyncEngine:
    """Create the async engine. The caller owns disposal (app shutdown)."""
    return create_async_engine(normalize_database_url(database_url), pool_pre_ping=True)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Session factory bound to ``engine`` (see module docstring)."""
    return async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def session_scope(
    factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession]:
    """One transaction: commit on success, rollback on error, always close."""
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except BaseException:
            await session.rollback()
            raise
