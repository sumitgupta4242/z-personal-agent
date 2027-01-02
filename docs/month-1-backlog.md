# Month-1 backlog — Foundations (Days 3–30)

One item per day, one meaningful commit per item. Each item states its
acceptance test: the commit lands only when that test passes. Sundays
and holidays are light review/docs days, still real commits.

**Month-1 exit gate:** authenticated streaming chat works locally via
Docker Compose; data persists in Postgres; the agent loop is bounded
and observable; the approval policy exists before any write tool; 30
golden tasks run in CI; cost/latency are measured from day one.

| Day / date | Item | Acceptance | Commit |
|---|---|---|---|
| 3 · Wed 23 Dec ✅ `9548293` | Monorepo scaffold: `apps/web`, `apps/api`, `packages/agent-core`, `packages/model-providers`, `packages/tools`, `packages/evals`, `workers/worker`, `infra/`, root `Makefile`, `.gitignore`, `.env.example` | Tree matches plan; each package README states ownership; `make help` works | `chore(repo): scaffold v2 monorepo` |
| 4 · Thu 24 Dec ✅ `ecc4b21` | Python tooling: `pyproject.toml`, Ruff, Pyright, pytest, pre-commit (incl. Gitleaks) | `make lint typecheck test` green on empty packages | `chore(python): configure linting, typing, tests, pre-commit` |
| 5 · Fri 25 Dec ✅ `f216b10` | Light day: `docs/architecture.md` (diagram, state machine, trust boundaries) + ADR-0002 modular monolith, ADR-0003 Postgres+pgvector vs ChromaDB | Decisions and alternatives recorded | `docs(adr): record monolith and pgvector decisions` |
| 6 · Sat 26 Dec ✅ `dcfb87f` | Frontend init: Next.js + TS strict + Tailwind + ESLint/Prettier + Vitest in `apps/web`; placeholder landing + chat shell | `pnpm lint typecheck test build` pass | `chore(web): initialise Next.js app with strict TypeScript` |
| 7 · Sun 27 Dec ✅ `28e7605` | Review/rest: week dev-log, groom Week-2 items, README quickstart stub | Dev-log states shipped/learned/next; backlog reprioritised | `docs(devlog): week 52 review and week 1 retrospective` |
| 8 · Mon 28 Dec ✅ `ba63764` | Dockerfiles (api, worker, web) + `.dockerignore`; multi-stage, non-root user | Images build; no `.env`/cache in image layers | `build(docker): add api, worker and web images` |
| 9 · Tue 29 Dec ✅ `9c830a1` | `docker-compose.yml`: api, web, worker, Postgres+pgvector, Redis; healthchecks; `make up/down/logs` | Fresh clone → one command → all services healthy | `build(compose): add local development stack` |
| 10 · Wed 30 Dec ✅ `cded6d4` | Typed config: Pydantic Settings, documented `.env.example`, fail-fast on missing vars, secret redaction in repr/logs | Missing var → clear startup error; test proves secrets never printed | `feat(config): add typed environment configuration` |
| 11 · Thu 31 Dec ✅ `9a41370` | Light day: core domain schemas (`AgentRun`, `Message`, `ToolCall`, `Approval`, `MemoryCandidate`, run-state enum) | Serialisation + invalid-input tests pass | `feat(agent-core): define core domain schemas` |
| 12 · Fri 1 Jan ✅ `cddeab4` | Light day: prompt registry + `prompts/system_v1.md`, versioning rule (change ⇒ version bump), snapshot test | Snapshot test fails on unversioned prompt edit | `feat(prompts): add versioned prompt registry` |
| 13 · Sat 2 Jan | DB foundation: SQLAlchemy async engine/session, Alembic, base-model conventions (id, timestamps, `user_id` rule) | Migration up/down clean on empty DB | `feat(db): initialise SQLAlchemy and Alembic` |
| 14 · Sun 3 Jan | Review + golden-task schema draft (fixture, allowed/forbidden actions, expected final state, budget, grader type) | Validator rejects a task missing expected state/forbidden actions | `feat(evals): define golden-task schema` |
| 15 · Mon 4 Jan | Initial schema migration: users, identities, refresh_sessions, conversations, messages, agent_runs, run_events | Integration test: user→conversation→message→run; cascade rules verified | `feat(db): add identity, conversation and run schema` |
| 16 · Tue 5 Jan | Structured JSON logging + request/correlation IDs + PII redaction utility | Test: token/email redacted; every log line carries request_id | `feat(observability): add structured logging and redaction` |
| 17 · Wed 6 Jan | `/health/live`, `/health/ready`, consistent error envelope, `/api/v1` router skeleton | Tests: healthy vs DB-down readiness; error shape stable | `feat(api): add health checks and error envelope` |
| 18 · Thu 7 Jan | Model-provider interface (chat, stream, tools, embeddings, usage, capabilities) + deterministic fake provider | Contract tests pass with no API keys; fake streams fixed tokens + usage | `feat(models): define provider interface and fake provider` |
| 19 · Fri 8 Jan | First hosted-model adapter with timeout, error mapping, token/latency capture | Mocked-HTTP tests: success, timeout, provider 5xx, malformed response | `feat(models): add hosted model adapter` |
| 20 · Sat 9 Jan | Context builder: section token budgets, pinned prefs before history, tool-schema pruning | Unit test: old history trimmed before pinned preferences; budget never exceeded | `feat(agent): add budgeted context builder` |
| 21 · Sun 10 Jan | Review/demo: wire fake provider through API, record 2-min demo, fix top friction bug found | Demo exists; bug fix has a regression test | `fix(api): <demo-found bug> with regression test` |
| 22 · Mon 11 Jan | GitHub Actions CI: Python + web lint/type/test, Docker build, Gitleaks, dependency scan; branch protection on `main` | Deliberate lint error on a test branch fails CI; direct push to main blocked | `ci: add pull-request quality gates and secret scanning` |
| 23 · Tue 12 Jan | Google OAuth sign-in (Authlib): start/callback, link by Google subject ID, incremental-scope principle | Mocked callback creates/links user; email-only matching rejected | `feat(auth): add Google OAuth sign-in` |
| 24 · Wed 13 Jan | Sessions: 15-min JWT access + rotating hashed refresh tokens (HttpOnly cookie), logout, revoke-all, reuse detection | Reused refresh token revokes the family; revoked token cannot refresh | `feat(auth): add rotating refresh sessions` |
| 25 · Thu 14 Jan | Authenticated user dependency + authorisation helpers; conversation CRUD API with cursor pagination | 401 unauthenticated; cross-user access returns 404 | `feat(conversations): add authenticated conversation API` |
| 26 · Fri 15 Jan | Bounded agent loop: state machine, max steps/timeout/budget, structured-output parser with one repair attempt | Fake-model trajectory stops at step limit; invalid-output tests pass | `feat(agent): add bounded runtime state machine` |
| 27 · Sat 16 Jan | Tool registry + manifest validation + first read-only tools (`time.now`, `calculator`, `notes.search` stub) | Duplicate names/invalid risk tiers rejected; no write tools exposed | `feat(tools): add typed tool registry and first read tools` |
| 28 · Sun 17 Jan | Policy engine + approval preview (payload hash, expiry) — before any real write tool exists; dev-log | Write tool blocked without approval; tampered args invalidate approval | `feat(policy): add risk policy and approval gate` |
| 29 · Mon 18 Jan | SSE streaming endpoint + run cancellation/disconnect handling; persist run lifecycle (tokens, latency, cost, prompt version) | Ordered token events + completion; cancel marks run cancelled and stops provider | `feat(chat): stream runs over SSE with cancellation` |
| 30 · Tue 19 Jan | Chat UI end-to-end + golden set v0 (30 tasks) + smoke-eval runner in CI; tag `v0.1.0`, Month-1 retro + demo | Playwright: sign in → send → streamed reply (fake provider); 30-task smoke eval green in CI; release notes published | `release: publish v0.1.0 foundations with smoke evals` |

## Rules that apply to every item

- No empty or fake commits; a missed day is logged honestly in the
  dev log, not disguised.
- Write tools never ship before the Day-28 approval gate.
- Secrets via environment only; Gitleaks in pre-commit (Day 4) and CI
  (Day 22). Nothing from v1 history enters this repo (ADR-0001).
- No spend without explicit approval; paid-API cap ~US$10/month.

## Week-2 groom (Day 7 review, 27 Dec 2026)

Theme: **a runnable local stack before any feature code.** Order is
deliberate and stays as planned: Dockerfiles (Day 8) → Compose stack
(Day 9) → typed config (Day 10) → domain schemas (Day 11) → prompt
registry (Day 12) → DB foundation (Day 13) → golden-task schema
(Day 14, light Sunday).

- Days 3-6 landed on plan, one commit each, gates green before push.
  No item is carried over, so Week 2 needs no catch-up slot.
- Risk 1: Day 8/9 image builds can eat the day (base-image pulls,
  pnpm store caching, pgvector image choice). Mitigation: minimal
  Dockerfiles first, optimisation only if a build is measurably slow.
- Risk 2: Day 10 config and Day 13 Alembic both touch `.env.example`;
  keep one documented variable list, added to — never forked.
- Risk 3: holiday-week pace (31 Dec / 1 Jan are light days by design).
  Schemas and prompt registry are sized to fit; if either slips, it
  moves to the next light day rather than borrowing from Day 13.
- Explicitly not in Week 2: CI (Day 22), auth (Day 23), any model
  call, any write tool. The approval gate still precedes write tools.
