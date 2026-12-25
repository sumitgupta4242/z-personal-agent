# Architecture

Status: target design, Month 1 (Days 1–30). This document describes what
is being built and why; the dev log records what has actually landed.
Decisions with alternatives live in `docs/adr/` — this file is the map,
the ADRs are the reasoning.

Guiding rule: **the LLM proposes; deterministic code validates,
authorises, executes, and records.** Every boundary below exists to make
that rule enforceable, testable, and cheap to run.

## System diagram

```mermaid
flowchart LR
    subgraph client["Client (untrusted)"]
        WEB["apps/web — Next.js"]
    end

    subgraph app["Application (one deployable, ADR-0002)"]
        API["apps/api — FastAPI<br/>auth · conversations · SSE"]
        CORE["packages/agent-core<br/>bounded state machine (pure, no I/O)"]
        POLICY["Policy + approval gate<br/>risk tiers · payload hash · expiry"]
        TOOLS["packages/tools<br/>typed tool registry"]
        MODELS["packages/model-providers<br/>provider interface + adapters"]
        WORKER["workers/worker — arq<br/>ingestion · reminders · evals"]
    end

    subgraph data["Data (system of record, ADR-0003)"]
        PG[("PostgreSQL + pgvector<br/>users · runs · memory · embeddings")]
        REDIS[("Redis<br/>queue · rate limits · cache")]
    end

    subgraph external["External (untrusted output)"]
        LLM["Model providers<br/>(hosted APIs, swappable)"]
        EXT["Tool backends<br/>Google Workspace etc."]
    end

    WEB -->|"HTTPS, /api/v1, SSE"| API
    API --> CORE
    CORE -->|"proposed tool call"| POLICY
    POLICY -->|"approved / read-only"| TOOLS
    POLICY -->|"write needs approval"| WEB
    TOOLS --> EXT
    CORE --> MODELS
    MODELS --> LLM
    API --> PG
    WORKER --> PG
    WORKER --> REDIS
    API --> REDIS
```

## Components and ownership

| Piece | Owns | Hard rules |
|---|---|---|
| `apps/web` | Chat UI, approval dialogs, memory inspector, usage view | No secrets in the browser; renders approval previews exactly as hashed |
| `apps/api` | Auth, authorisation, conversation/run APIs, SSE streaming | Every query scoped by `user_id`; cross-user access returns 404, not 403 |
| `packages/agent-core` | Run state machine, context builder, structured-output parsing | Pure: no I/O, no provider SDKs, no clock except injected — fully unit-testable with a fake model |
| `packages/model-providers` | One interface (chat, stream, tools, embeddings, usage) + adapters | Provider quirks stop here; timeouts and error mapping are the adapter's job |
| `packages/tools` | Typed tool manifests: name, schema, risk tier, side effects | Duplicate names and invalid risk tiers are rejected at registration; no write tool before the approval gate exists (Day 28) |
| `workers/worker` | Document ingestion, reminders, scheduled evals | Jobs idempotent and resumable; a retried job must not double-send or double-write |
| PostgreSQL + pgvector | System of record: identity, runs, memory, embeddings | See ADR-0003; migrations clean from an empty database |
| Redis | arq queue, rate limits, short-lived cache | Never the only copy of anything that matters |

## Agent run state machine

The runtime is a bounded state machine, not an open-ended loop. A run
that cannot finish inside its step, time, and token/cost budgets stops
and says so — it never silently keeps spending.

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: worker/API picks up
    running --> awaiting_approval: write tool proposed
    awaiting_approval --> running: user approves (hash matches, not expired)
    awaiting_approval --> cancelled: user declines or approval expires
    running --> completed: final answer persisted
    running --> failed: provider/tool error, invalid output after one repair
    running --> cancelled: user cancels / disconnect policy
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

Invariants (each becomes a test when the runtime lands, Day 26):

- **Bounded:** max steps, wall-clock timeout, and token/cost budget are
  checked before every model call, not after.
- **One repair attempt** for malformed structured output, then the run
  fails visibly — no infinite retry against a confused model.
- **Approval binds to the payload:** the approval stores a hash of the
  exact tool name + arguments; tampered arguments invalidate it.
- **Persisted lifecycle:** every transition writes a `run_events` row
  with tokens, latency, cost, and prompt version, so a run can be
  replayed and graded after the fact.
- **Cancellation is real:** cancelling marks the run cancelled and stops
  provider/tool work; it is not just hiding a spinner.

## Trust boundaries

1. **Browser → API.** The client is untrusted: all authorisation is
   server-side, sessions are rotating and revocable, and the approval
   dialog shows the exact payload that will execute.
2. **LLM output → tool execution.** Model output is untrusted input.
   Tool calls are schema-validated, risk-tiered, and — for writes —
   approval-gated before anything executes. This is the Day-1 audit's
   central lesson: v1 had send/delete/make-public tools with no gate.
3. **Retrieved content → prompt.** Documents, emails, and web content
   are data, never instructions. Retrieval is ACL-filtered by user
   before ranking, and prompt-injection cases are part of the eval
   suite with a zero-bypass bar.
4. **Secrets.** Environment only, never in Git (Gitleaks pre-commit,
   Day 4), never in logs (redaction utility, Day 16), never in the
   browser bundle.
5. **User isolation.** Memory, documents, and runs are per-user;
   isolation is tested, including deletion actually deleting
   (rows, embeddings, and derived memory).

## Memory vs retrieval

Tiered memory (preferences, facts, episodic summaries — each with
provenance and an edit/delete path) is deliberately separate from
hybrid RAG over documents. Conflating them makes both un-auditable:
memory must be correctable by the user, retrieval must be measurable
against labelled queries. Both live in PostgreSQL/pgvector (ADR-0003),
but in different tables with different rules.

## Evaluation hooks

The architecture is eval-shaped from the start: persisted runs, a fake
model provider, versioned prompts and tool schemas, and golden tasks
that grade final state (draft exists, sent count = 0, fields correct)
rather than vibes. Forbidden actions in a task are graded as hard
failures — an approval bypass blocks a release regardless of task
success rate.

## What this deliberately is not

- Not microservices or Kubernetes (ADR-0002) — one deployable, clear
  module boundaries, split only when a measured bottleneck demands it.
- Not a foundation model — hosted/open models behind a provider
  interface, with a Month-4 LoRA for tool-calling/JSON reliability.
- Not autonomous writes — the approval gate is a feature, not friction
  to be removed later.
