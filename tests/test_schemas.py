"""Day-11 contract tests: core domain schemas.

Acceptance from the plan: serialisation and invalid-input tests pass.
Every model must round-trip through JSON unchanged (runs cross process
boundaries), and the invalid combinations the schemas claim to forbid
must actually be rejected.
"""

import importlib.util
import sys
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from uuid import uuid4

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parent.parent


def _load_schemas() -> ModuleType:
    # packages/agent-core is not an installable package yet; load by
    # path, as with apps/api/config.py, until packaging lands.
    path = ROOT / "packages" / "agent-core" / "schemas.py"
    spec = importlib.util.spec_from_file_location("agent_core_schemas", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["agent_core_schemas"] = module
    spec.loader.exec_module(module)
    return module


schemas = _load_schemas()
NOW = datetime(2026, 12, 31, 12, 0, tzinfo=UTC)
HASH = "a" * 64


def _round_trip(model: object) -> None:
    cls = type(model)
    restored = cls.model_validate_json(model.model_dump_json())  # type: ignore[attr-defined]
    assert restored == model


def test_all_models_round_trip_through_json() -> None:
    run = schemas.AgentRun(
        user_id=uuid4(),
        conversation_id=uuid4(),
        state=schemas.RunState.SUCCEEDED,
        prompt_version="system_v1",
        step_count=3,
        input_tokens=120,
        output_tokens=45,
        cost_usd=Decimal("0.0012"),
        created_at=NOW,
        started_at=NOW,
        finished_at=NOW + timedelta(seconds=4),
    )
    _round_trip(run)
    _round_trip(
        schemas.Message(
            conversation_id=uuid4(), role=schemas.MessageRole.USER, content="hi", created_at=NOW
        )
    )
    _round_trip(
        schemas.ToolCall(
            run_id=run.id,
            name="notes.search",
            arguments={"query": "rent", "limit": 5},
            created_at=NOW,
        )
    )
    _round_trip(
        schemas.Approval(
            run_id=run.id,
            tool_call_id=uuid4(),
            payload_hash=HASH,
            created_at=NOW,
            expires_at=NOW + timedelta(minutes=10),
        )
    )
    _round_trip(
        schemas.MemoryCandidate(
            user_id=uuid4(),
            kind=schemas.MemoryKind.PREFERENCE,
            content="Prefers concise answers",
            confidence=0.9,
            created_at=NOW,
        )
    )


def test_run_state_transitions() -> None:
    state = schemas.RunState
    assert state.QUEUED.can_transition_to(state.RUNNING)
    assert state.RUNNING.can_transition_to(state.WAITING_APPROVAL)
    assert state.WAITING_APPROVAL.can_transition_to(state.RUNNING)
    assert not state.QUEUED.can_transition_to(state.SUCCEEDED)
    for terminal in (state.SUCCEEDED, state.FAILED, state.CANCELLED):
        assert terminal.is_terminal
        assert not any(terminal.can_transition_to(target) for target in state)


def test_models_are_frozen_and_closed() -> None:
    message = schemas.Message(conversation_id=uuid4(), role=schemas.MessageRole.USER, content="hi")
    with pytest.raises(ValidationError):
        message.content = "edited"  # type: ignore[misc]
    with pytest.raises(ValidationError):
        schemas.Message(
            conversation_id=uuid4(),
            role=schemas.MessageRole.USER,
            content="hi",
            unexpected="field",
        )


def test_naive_datetimes_rejected() -> None:
    with pytest.raises(ValidationError, match="timezone-aware"):
        schemas.Message(
            conversation_id=uuid4(),
            role=schemas.MessageRole.USER,
            content="hi",
            created_at=datetime(2026, 12, 31, 12, 0),
        )


def test_message_validation() -> None:
    with pytest.raises(ValidationError):
        schemas.Message(conversation_id=uuid4(), role=schemas.MessageRole.USER, content="  ")
    with pytest.raises(ValidationError, match="tool_call_id"):
        schemas.Message(conversation_id=uuid4(), role=schemas.MessageRole.TOOL, content="{}")
    with pytest.raises(ValidationError, match="tool_call_id"):
        schemas.Message(
            conversation_id=uuid4(),
            role=schemas.MessageRole.USER,
            content="hi",
            tool_call_id=uuid4(),
        )


def test_tool_call_validation() -> None:
    with pytest.raises(ValidationError):
        schemas.ToolCall(run_id=uuid4(), name="search")  # not namespaced
    with pytest.raises(ValidationError):
        schemas.ToolCall(run_id=uuid4(), name="Notes.Search")  # not lowercase
    with pytest.raises(ValidationError, match="error"):
        schemas.ToolCall(run_id=uuid4(), name="notes.search", status=schemas.ToolCallStatus.FAILED)
    with pytest.raises(ValidationError, match="error"):
        schemas.ToolCall(run_id=uuid4(), name="notes.search", error="boom")


def test_approval_validation() -> None:
    with pytest.raises(ValidationError):
        schemas.Approval(
            run_id=uuid4(),
            tool_call_id=uuid4(),
            payload_hash="not-a-hash",
            created_at=NOW,
            expires_at=NOW + timedelta(minutes=10),
        )
    with pytest.raises(ValidationError, match="expires_at"):
        schemas.Approval(
            run_id=uuid4(),
            tool_call_id=uuid4(),
            payload_hash=HASH,
            created_at=NOW,
            expires_at=NOW,
        )
    with pytest.raises(ValidationError, match="decided_at"):
        schemas.Approval(
            run_id=uuid4(),
            tool_call_id=uuid4(),
            payload_hash=HASH,
            status=schemas.ApprovalStatus.APPROVED,
            created_at=NOW,
            expires_at=NOW + timedelta(minutes=10),
        )


def test_memory_candidate_validation() -> None:
    with pytest.raises(ValidationError):
        schemas.MemoryCandidate(
            user_id=uuid4(), kind=schemas.MemoryKind.SEMANTIC, content="x", confidence=1.5
        )
    with pytest.raises(ValidationError):
        schemas.MemoryCandidate(
            user_id=uuid4(), kind=schemas.MemoryKind.SEMANTIC, content="x", confidence=-0.1
        )


def test_agent_run_validation() -> None:
    base = {"user_id": uuid4(), "conversation_id": uuid4(), "prompt_version": "system_v1"}
    with pytest.raises(ValidationError, match="max_steps"):
        schemas.AgentRun(**base, step_count=11, max_steps=10)
    with pytest.raises(ValidationError):
        schemas.AgentRun(**{**base, "prompt_version": "system"})  # unversioned
    with pytest.raises(ValidationError, match="finished_at"):
        schemas.AgentRun(**base, state=schemas.RunState.SUCCEEDED, started_at=NOW, created_at=NOW)
    with pytest.raises(ValidationError, match="error"):
        schemas.AgentRun(
            **base,
            state=schemas.RunState.FAILED,
            started_at=NOW,
            finished_at=NOW,
            created_at=NOW,
        )
    with pytest.raises(ValidationError, match="started_at"):
        schemas.AgentRun(**base, started_at=NOW, created_at=NOW)  # still queued


def test_cancelled_from_queued_needs_no_start() -> None:
    run = schemas.AgentRun(
        user_id=uuid4(),
        conversation_id=uuid4(),
        prompt_version="system_v1",
        state=schemas.RunState.CANCELLED,
        created_at=NOW,
        finished_at=NOW,
    )
    assert run.state.is_terminal
