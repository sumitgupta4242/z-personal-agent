"""Core domain schemas (Day 11).

The shared vocabulary every other layer speaks: an ``AgentRun`` moves
through a bounded state machine, exchanges ``Message`` objects, emits
``ToolCall`` objects, pauses for ``Approval`` before any write, and
proposes ``MemoryCandidate`` objects for later extraction.

Rules, in order of importance:

1. Pure domain: no I/O, no provider SDKs, no DB types here. Persistence
   (Day 13/15) maps to these schemas; it does not redefine them.
2. Invalid states are unrepresentable where cheap: frozen models,
   unknown fields rejected, timezone-aware timestamps only, and
   cross-field validators for the combinations that must never exist
   (a terminal run with no finish time, a failed tool call with no
   error, an approval decided before it was created).
3. Serialisation is the contract: every model round-trips through JSON
   unchanged, because runs cross process boundaries (API -> worker ->
   SSE) and get persisted as event payloads.

The run-state transition map lives here, next to the enum, so the
Day-26 runtime enforces exactly the transitions the schema declares —
one definition, not a copy in the runtime that can drift.
"""

from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Self
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator


def _utcnow() -> datetime:
    return datetime.now(UTC)


class _DomainModel(BaseModel):
    """Base for every domain schema: immutable, closed, validated."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    @field_validator("*", mode="after")
    @classmethod
    def _datetimes_must_be_aware(cls, value: object) -> object:
        # A naive datetime is a bug, not a timezone guess: runs are
        # created in one process and read in another, possibly in a
        # different local timezone. Reject rather than assume.
        if isinstance(value, datetime) and value.tzinfo is None:
            raise ValueError("datetime must be timezone-aware")
        return value


class RunState(StrEnum):
    """Lifecycle of one agent run (enforced by the Day-26 runtime)."""

    QUEUED = "queued"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"

    @property
    def is_terminal(self) -> bool:
        return self in _TERMINAL_STATES

    def can_transition_to(self, target: "RunState") -> bool:
        return target in _ALLOWED_TRANSITIONS[self]


_TERMINAL_STATES: frozenset[RunState] = frozenset(
    {RunState.SUCCEEDED, RunState.FAILED, RunState.CANCELLED}
)

# The bounded loop in one table: a run may pause for approval and
# resume, but terminal states have no outgoing edges — a finished run
# is never resurrected, a retry is a new run.
_ALLOWED_TRANSITIONS: dict[RunState, frozenset[RunState]] = {
    RunState.QUEUED: frozenset({RunState.RUNNING, RunState.CANCELLED}),
    RunState.RUNNING: frozenset(
        {
            RunState.WAITING_APPROVAL,
            RunState.SUCCEEDED,
            RunState.FAILED,
            RunState.CANCELLED,
        }
    ),
    RunState.WAITING_APPROVAL: frozenset({RunState.RUNNING, RunState.FAILED, RunState.CANCELLED}),
    RunState.SUCCEEDED: frozenset(),
    RunState.FAILED: frozenset(),
    RunState.CANCELLED: frozenset(),
}


class MessageRole(StrEnum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(_DomainModel):
    """One message in a conversation, as the agent loop sees it."""

    id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID
    role: MessageRole
    content: str = Field(min_length=1)
    # Set for role=tool: which ToolCall this message answers.
    tool_call_id: UUID | None = None
    token_count: int | None = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=_utcnow)

    @model_validator(mode="after")
    def _tool_messages_name_their_call(self) -> Self:
        if self.role is MessageRole.TOOL and self.tool_call_id is None:
            raise ValueError("tool message must name its tool_call_id")
        if self.role is not MessageRole.TOOL and self.tool_call_id is not None:
            raise ValueError("only tool messages carry a tool_call_id")
        return self


class RiskTier(StrEnum):
    """How dangerous a tool call is; drives the Day-28 approval gate."""

    READ = "read"
    WRITE = "write"
    DESTRUCTIVE = "destructive"


class ToolCallStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ToolCall(_DomainModel):
    """A single tool invocation proposed by the model.

    ``arguments`` is JSON-only by construction (``JsonValue``): what
    the approval preview hashes (Day 28) is exactly what executes, so
    arguments that cannot serialise cannot exist.
    """

    id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    # Namespaced names only, e.g. "time.now", "notes.search": the
    # namespace is what the registry (Day 27) groups policy by.
    name: str = Field(pattern=r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$")
    arguments: dict[str, JsonValue] = Field(default_factory=dict)
    risk_tier: RiskTier = RiskTier.READ
    status: ToolCallStatus = ToolCallStatus.PENDING
    result: JsonValue = None
    error: str | None = Field(default=None, min_length=1)
    created_at: datetime = Field(default_factory=_utcnow)

    @model_validator(mode="after")
    def _error_matches_status(self) -> Self:
        if self.status is ToolCallStatus.FAILED and self.error is None:
            raise ValueError("failed tool call must carry an error")
        if self.status is not ToolCallStatus.FAILED and self.error is not None:
            raise ValueError("only failed tool calls carry an error")
        return self


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class Approval(_DomainModel):
    """A human decision gate for one write/destructive tool call.

    ``payload_hash`` binds the decision to the exact arguments shown in
    the preview: if the arguments change after approval, the hash
    changes and the approval no longer applies (enforced Day 28).
    """

    id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    tool_call_id: UUID
    payload_hash: str = Field(pattern=r"^[0-9a-f]{64}$")  # SHA-256 hex
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = Field(default_factory=_utcnow)
    expires_at: datetime
    decided_at: datetime | None = None
    decided_by: UUID | None = None

    @model_validator(mode="after")
    def _decision_is_consistent(self) -> Self:
        if self.expires_at <= self.created_at:
            raise ValueError("expires_at must be after created_at")
        decided = self.status in (ApprovalStatus.APPROVED, ApprovalStatus.REJECTED)
        if decided and self.decided_at is None:
            raise ValueError("decided approval must carry decided_at")
        if not decided and self.decided_at is not None:
            raise ValueError("undecided approval cannot carry decided_at")
        if self.decided_at is not None and self.decided_at < self.created_at:
            raise ValueError("decided_at cannot precede created_at")
        return self


class MemoryKind(StrEnum):
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PREFERENCE = "preference"
    PROCEDURAL = "procedural"


class Sensitivity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class MemoryCandidate(_DomainModel):
    """A proposed memory, before the extraction pipeline judges it.

    Candidates are not memories: the Day-33 pipeline runs sensitivity,
    dedupe and conflict checks and may store, ask, or discard. The
    schema only guarantees the proposal is well-formed and scored.
    """

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    kind: MemoryKind
    content: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    sensitivity: Sensitivity = Sensitivity.LOW
    source_message_id: UUID | None = None
    created_at: datetime = Field(default_factory=_utcnow)


class AgentRun(_DomainModel):
    """One bounded execution of the agent loop for one user turn.

    Budget fields (steps, tokens, cost) are recorded on the run itself
    so a run's limits and its actual spend are auditable from one
    object — the eval harness (Day 14/30) grades against these.
    """

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    conversation_id: UUID
    state: RunState = RunState.QUEUED
    # Versioned prompt (Day 12): a run must name the exact prompt that
    # produced it, or its behaviour cannot be reproduced or graded.
    prompt_version: str = Field(pattern=r"^[a-z][a-z0-9_]*_v[0-9]+$")
    model_provider: str | None = None
    model_name: str | None = None
    step_count: int = Field(default=0, ge=0)
    max_steps: int = Field(default=10, gt=0)
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    cost_usd: Decimal = Field(default=Decimal("0"), ge=0)
    error: str | None = Field(default=None, min_length=1)
    created_at: datetime = Field(default_factory=_utcnow)
    started_at: datetime | None = None
    finished_at: datetime | None = None

    @model_validator(mode="after")
    def _lifecycle_is_consistent(self) -> Self:
        if self.step_count > self.max_steps:
            raise ValueError("step_count cannot exceed max_steps")
        if self.state is RunState.QUEUED and self.started_at is not None:
            raise ValueError("queued run cannot have started_at")
        # Cancelled-from-queued is the one exception: it never ran.
        if self.state not in (RunState.QUEUED, RunState.CANCELLED) and self.started_at is None:
            raise ValueError("started run must carry started_at")
        if self.state.is_terminal and self.finished_at is None:
            raise ValueError("terminal run must carry finished_at")
        if not self.state.is_terminal and self.finished_at is not None:
            raise ValueError("unfinished run cannot carry finished_at")
        if self.state is RunState.FAILED and self.error is None:
            raise ValueError("failed run must carry an error")
        if self.state is not RunState.FAILED and self.error is not None:
            raise ValueError("only failed runs carry an error")
        if (
            self.started_at is not None
            and self.finished_at is not None
            and self.finished_at < self.started_at
        ):
            raise ValueError("finished_at cannot precede started_at")
        return self
