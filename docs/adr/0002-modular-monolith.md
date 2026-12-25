# ADR-0002: Modular monolith, not microservices

- **Status:** Accepted
- **Date:** 2026-12-25 (Day 5; shape chosen in the 180-day plan,
  2026-12-19, recorded here)

## Context

V2 has several distinct concerns — web UI, API, agent runtime, tool
registry, model providers, background worker, evals — and one developer
building it in daily commits alongside a job search. The system must be
production-shaped (auth, approvals, observability, evals, deployment)
without spending its budget on distributed-systems overhead that a
single-user-then-small-scale product does not yet need.

The Day-3 scaffold already encodes the module boundaries:
`apps/web`, `apps/api`, `packages/agent-core`,
`packages/model-providers`, `packages/tools`, `packages/evals`,
`workers/worker`, `infra/`. The question this ADR settles is whether
those boundaries are deployment boundaries or code boundaries.

## Decision

One deployable application (API + worker processes from the same
codebase and image), with strict internal module boundaries:

- `agent-core` stays pure — no I/O, no provider SDKs — so the runtime
  is unit-testable with a fake model.
- Cross-module calls go through typed interfaces (tool manifests,
  provider interface, domain schemas), never by reaching into another
  module's internals or tables.
- PostgreSQL is the only system of record; Redis is queue/cache only
  (ADR-0003).
- The worker is a separate process, not a separate service: same code,
  same release, scaled independently only if queue depth demands it.

A module may be extracted into its own service later only when a
measured bottleneck (not a hunch) demands it, and the typed interfaces
are what make that extraction a refactor instead of a rewrite.

## Alternatives considered

- **Microservices from day one.** Rejected: network boundaries between
  every concern would multiply auth, tracing, deployment, and failure
  modes before there is a single user. At this scale it is resume
  theatre, and it would slow the daily-commit cadence that is the
  project's engine.
- **Kubernetes.** Rejected for the same reason; one host / one compose
  stack with healthchecks and immutable images covers Month 1–3 needs.
  Revisit only with real multi-tenant load.
- **Single flat package (no modules).** Rejected: the boundaries are
  the design. Without them, "the LLM proposes, deterministic code
  authorises" cannot be enforced or tested in isolation, and the
  codebase becomes the v1 prototype with better intentions.
- **Serverless functions per tool.** Rejected: cold starts and
  per-function deployment complicate streaming (SSE), approval state,
  and run persistence, for no cost benefit at this scale.

## Consequences

- One CI pipeline, one image, one rollback story; a fresh clone runs
  with one command (Day 9 compose stack).
- Refactors across modules are compiler/type-checker assisted
  (Pyright strict, Day 4) instead of versioned-API negotiations.
- Risk: boundary erosion over time. Mitigations are the ownership
  READMEs from Day 3, import discipline in review, and contract tests
  at the tool/provider interfaces.
- Scaling limit is honest: vertical first, extract the worker or the
  ingestion path only when metrics say so.
