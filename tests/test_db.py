"""Day-13 tests: DB foundation.

Acceptance from the plan: migration up/down clean on an empty DB.
Plus the conventions every later table relies on — UUID ids,
DB-clock timezone-aware timestamps, the ``user_id`` rule — and the
session transaction boundary (commit on success, rollback on error),
proven against SQLite so the suite needs no running Postgres. The
same code paths run on Postgres/asyncpg in the Compose stack; the
driver is the only difference.
"""

import asyncio
import sqlite3
import uuid
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column

from db.base import NAMING_CONVENTION, Base, IdMixin, TimestampMixin, UserOwnedMixin
from db.session import (
    create_db_engine,
    create_session_factory,
    normalize_database_url,
    session_scope,
)

ROOT = Path(__file__).resolve().parent.parent


class _Note(IdMixin, TimestampMixin, UserOwnedMixin, Base):
    """Throwaway model exercising every Day-13 convention at once."""

    __tablename__ = "test_notes"

    body: Mapped[str] = mapped_column(String(200), nullable=False)


def test_naming_convention_is_deterministic() -> None:
    assert Base.metadata.naming_convention == NAMING_CONVENTION
    assert NAMING_CONVENTION["pk"] == "pk_%(table_name)s"
    assert NAMING_CONVENTION["fk"].startswith("fk_%(table_name)s_")


def test_mixin_columns_follow_the_conventions() -> None:
    table = _Note.__table__
    assert table.c.id.primary_key
    assert table.c.user_id.nullable is False
    assert table.c.user_id.index is True
    for name in ("created_at", "updated_at"):
        column = table.c[name]
        assert column.nullable is False
        assert column.server_default is not None
        assert getattr(column.type, "timezone", False) is True


def test_normalize_database_url_selects_async_driver() -> None:
    assert (
        normalize_database_url("postgresql://u:p@db:5432/z") == "postgresql+asyncpg://u:p@db:5432/z"
    )
    assert (
        normalize_database_url("postgres://u:p@db:5432/z") == "postgresql+asyncpg://u:p@db:5432/z"
    )
    # Already-async and test URLs pass through untouched.
    assert (
        normalize_database_url("postgresql+asyncpg://u:p@db:5432/z")
        == "postgresql+asyncpg://u:p@db:5432/z"
    )
    assert normalize_database_url("sqlite+aiosqlite://") == "sqlite+aiosqlite://"


def test_session_scope_commits_and_rolls_back() -> None:
    async def run() -> None:
        engine = create_db_engine("sqlite+aiosqlite://")
        factory = create_session_factory(engine)
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        owner = uuid.uuid4()
        async with session_scope(factory) as session:
            session.add(_Note(user_id=owner, body="committed"))

        with pytest.raises(RuntimeError, match="boom"):
            async with session_scope(factory) as session:
                session.add(_Note(user_id=owner, body="rolled back"))
                await session.flush()
                raise RuntimeError("boom")

        async with session_scope(factory) as session:
            bodies = list((await session.scalars(select(_Note.body))).all())
            notes = list((await session.scalars(select(_Note))).all())
        assert bodies == ["committed"]
        # expire_on_commit=False: attributes stay readable after commit.
        assert notes[0].user_id == owner
        assert notes[0].created_at is not None
        await engine.dispose()

    asyncio.run(run())


def _alembic_config(db_path: Path) -> Config:
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "apps" / "api" / "migrations"))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")
    return config


def _alembic_version(db_path: Path) -> str | None:
    with sqlite3.connect(db_path) as connection:
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if "alembic_version" not in tables:
            return None
        row = connection.execute("SELECT version_num FROM alembic_version").fetchone()
        return str(row[0]) if row else None


def test_migration_up_and_down_clean_on_empty_db(tmp_path: Path) -> None:
    db_path = tmp_path / "empty.db"
    config = _alembic_config(db_path)

    command.upgrade(config, "head")
    assert _alembic_version(db_path) == "0001"

    command.downgrade(config, "base")
    assert _alembic_version(db_path) is None

    # And up again: a clean downgrade leaves nothing half-applied.
    command.upgrade(config, "head")
    assert _alembic_version(db_path) == "0001"
