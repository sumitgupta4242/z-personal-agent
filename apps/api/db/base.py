"""Declarative base and column conventions (Day 13).

Every table in this project follows the same conventions, enforced by
mixins instead of copy-pasted columns:

1. ``id`` is a UUID primary key, generated in Python (``uuid4``) so a
   row has its identity before it is flushed — the agent runtime
   (Day 26) can reference a run/tool call in events and approvals
   without a round-trip. UUIDs also never leak row counts or ordering
   the way serial ids do.
2. ``created_at``/``updated_at`` are timezone-aware timestamps set by
   the database (``server_default=now()``), not by application code —
   one clock (the DB's) orders every row, and a row inserted outside
   the ORM still gets honest timestamps.
3. The ``user_id`` rule: every user-owned table carries a non-null,
   indexed ``user_id``. Cross-user isolation (Month-5 audit) is only
   testable if ownership is a column on the row itself, never inferred
   through a join chain. The foreign key to ``users.id`` is added with
   the users table on Day 15; the column convention starts here so no
   table is ever created without it.
4. Constraint/index names follow one naming convention, so Alembic
   autogenerate produces deterministic names and a migration diff is
   reviewable instead of full of random ``*_key``/``*_fkey`` suffixes.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, MetaData, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Shared declarative base; ``Base.metadata`` is Alembic's target."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class IdMixin:
    """UUID primary key, generated client-side (see module docstring)."""

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    """DB-clock ``created_at``/``updated_at``, always timezone-aware."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class UserOwnedMixin:
    """The ``user_id`` rule: ownership is a column, never a join chain.

    The FK to ``users.id`` lands with the users table (Day 15); until
    then the column is a plain indexed UUID so the convention — and
    the isolation tests that rely on it — holds from the first table.
    """

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
