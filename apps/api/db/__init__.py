"""Database foundation (Day 13): base conventions + async sessions.

Models land Day 15 (users, conversations, messages, agent_runs, ...)
on top of ``Base`` and the mixins; Alembic migrations live in
``apps/api/migrations`` with ``Base.metadata`` as the target.
"""

from .base import NAMING_CONVENTION, Base, IdMixin, TimestampMixin, UserOwnedMixin
from .session import (
    create_db_engine,
    create_session_factory,
    normalize_database_url,
    session_scope,
)

__all__ = [
    "NAMING_CONVENTION",
    "Base",
    "IdMixin",
    "TimestampMixin",
    "UserOwnedMixin",
    "create_db_engine",
    "create_session_factory",
    "normalize_database_url",
    "session_scope",
]
