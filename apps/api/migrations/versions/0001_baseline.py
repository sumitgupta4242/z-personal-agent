"""Baseline: establish migration tracking, no tables yet.

Day 13 is the DB foundation (engine/session, base conventions,
Alembic). The first real tables — users, identities,
refresh_sessions, conversations, messages, agent_runs, run_events —
land Day 15 as revision 0002 on top of this baseline. A no-op first
revision proves the whole chain (env, URL resolution, up/down) on an
empty database before any schema depends on it, and gives every
environment an explicit ``alembic_version`` row to report.

Revision ID: 0001
Revises:
Create Date: 2027-01-02

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """No schema yet — tables arrive in 0002 (Day 15)."""


def downgrade() -> None:
    """Back to a truly empty database (Alembic drops its version row)."""
