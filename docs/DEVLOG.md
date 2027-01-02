# Dev Log

## 2026-12-19 — Kickoff: v2 repo created
- Decision: new repo `z-personal-agent`; Z AI-Agent stays public as v1.
  Clean production boundaries, no inherited secrets/licence risk, and a
  clearer v1 → v2 engineering story.
- 180-day execution plan written: Day 1 Mon 21 Dec 2026 (v1 audit),
  Day 180 Fri 18 Jun 2027 (v1.0.0 launch). One meaningful commit/day.
- Architecture: modular monolith — FastAPI + arq + Next.js +
  PostgreSQL/pgvector + Redis; custom bounded state-machine orchestrator;
  typed tool registry; approval gates; tiered memory; hybrid RAG;
  Harbor-style golden-task evals.
- Next (Day 1, Mon 21 Dec): audit v1 (secrets scan, licences,
  keep/discard) and write the migration plan.

## 2026-12-20 — Pre-Day-1: v1 audit preparation
- Wrote `docs/v1-audit-checklist.md`: scope and acceptance bar for the
  Day-1 audit of Z AI-Agent (v1) — full-history secret scan, dependency/
  licence inventory, keep/discard table, behaviours to preserve as
  golden-task seeds.
- Noted from v1 history that a past commit removed sensitive OAuth
  credentials, so the audit must scan history, not just HEAD, and nothing
  from v1 history gets copied into v2.
- Learned: preparation is part of the design — deciding the keep/discard
  criteria before reading v1 code keeps the audit honest instead of
  rationalising whatever is already there.
- Next (Day 1, Mon 21 Dec): run the audit against the checklist and write
  `docs/migration-from-v1.md`.

## 2026-12-21 — Day 1: v1 audit
- Audited Z AI-Agent (v1) against the checklist and wrote
  `docs/migration-from-v1.md`: keep/discard table, dependency/licence
  inventory, golden-task seeds, open questions.
- Correction: v1 is Streamlit + local Ollama + 28 Google Workspace
  tools — no LangChain, ChromaDB, RAG or Telegram, despite earlier
  descriptions. README fixed in this commit. The missing pieces
  (memory, retrieval, approvals, evals) are the v2 scope.
- Security finding: v1 history still contains the OAuth credential
  material removed in a later commit — removal is not erasure.
  Rotation/revocation decision flagged for Sumit; nothing from v1
  history enters v2. Local Gitleaks run did not complete here, so
  that scan stays an explicit follow-up, not a claimed result.
- Learned: v1's riskiest design choice was write tools with no
  approval gate (send/delete/make-public). That single gap justifies
  v2's policy-before-write-tools ordering.
- Next (Day 2, Tue 22 Dec): repo already exists (ahead of plan), so
  Day 2 becomes ADR-0001 (new-repo decision) + Month-1 issue backlog
  with acceptance criteria.

## 2026-12-22 — Day 2: ADR-0001 + Month-1 backlog
- Repo already existed (created 19 Dec, ahead of the plan's Day 2), so
  today recorded the decision instead of re-creating it:
  `docs/adr/0001-new-repo.md` — new public repo for v2, v1 stays public
  and cross-linked, nothing from v1 history copied in. Alternatives
  (evolve in place, private-until-launch, microservices) recorded with
  reasons.
- Wrote `docs/month-1-backlog.md`: 28 items for Days 3–30, each with
  its acceptance test and planned commit message, plus the Month-1
  exit gate. GitHub issues are not filed yet — the backlog doc is the
  source of truth until filing is worth the noise.
- Learned: an ADR written after the fact is still worth it if it is
  honest about when the decision was taken — future-me (and an
  interviewer) needs the alternatives, not just the outcome.
- Next (Day 3, Wed 23 Dec): monorepo scaffold (`apps/`, `packages/`,
  `workers/`, `infra/`, Makefile, `.gitignore`, `.env.example`).

## 2026-12-23 — Day 3: monorepo scaffold
- Scaffolded the v2 layout: `apps/web`, `apps/api`,
  `packages/agent-core`, `packages/model-providers`, `packages/tools`,
  `packages/evals`, `workers/worker`, `infra/`, root `Makefile`,
  `.gitignore`, `.env.example`. Each package README states what it owns,
  its hard rules, and which day its first real code lands — no empty
  placeholder code pretending to be features.
- Rules written into the scaffold itself: agent-core stays pure (no I/O,
  no provider SDKs); no write tool before the Day-28 approval gate;
  secrets via environment only (`.env` git-ignored, `.env.example`
  names-only); worker jobs idempotent/resumable.
- `make help` and `make tree` verified locally. `make lint typecheck
  test` deliberately do not exist yet — that is Day 4's commit, and a
  stub that always passes would be a fake green.
- Learned: a scaffold is a set of boundary decisions, not folders. The
  ownership READMEs are where future-me checks "does this belong here?"
  before the codebase is big enough to argue back.
- Next (Day 4, Thu 24 Dec): Python tooling — `pyproject.toml`, Ruff,
  Pyright, pytest, pre-commit incl. Gitleaks; `make lint typecheck
  test` green on the empty packages.

## 2026-12-24 — Day 4: Python tooling
- One root `pyproject.toml` for the monorepo: Python 3.12 floor
  (`.python-version`), uv-managed environment (`package = false` — the
  root is not an installable package), dev toolchain pinned exactly
  (Ruff, Pyright, pytest, pre-commit) with `uv.lock` committed.
- Gates: Ruff lint + format (E/F/I/UP/B/SIM/RUF, line length 100),
  Pyright **strict** from day one while the codebase is still empty,
  pytest. `make lint typecheck test` (or `make check`) all green;
  `tests/test_tooling_smoke.py` pins the contract itself — pinned dev
  tools, strict mode, Makefile gates, Gitleaks hook — so loosening the
  bar fails a test instead of passing silently.
- Pre-commit: Ruff (fix + format), standard file checks, and Gitleaks.
  That last one is the Day-1 lesson applied: v1's history still holds
  OAuth credential material, so v2 stops secrets at the commit.
- Learned: strict typing is cheapest before there is code to argue
  with. Setting the bar on empty packages means every later day writes
  to it from the first line, instead of a painful tightening migration.
- Next (Day 5, Fri 25 Dec): light day — `docs/architecture.md` +
  ADR-0002 (modular monolith) + ADR-0003 (Postgres+pgvector vs ChromaDB).

## 2026-12-25 — Day 5: architecture doc + ADR-0002/0003
- Light day, docs only: `docs/architecture.md` is the map — system
  diagram (Mermaid), component ownership with hard rules, the bounded
  run state machine (queued → running → awaiting_approval →
  completed/failed/cancelled) with its invariants, five trust
  boundaries, memory-vs-retrieval separation, and eval hooks.
- `docs/adr/0002-modular-monolith.md`: one deployable, strict module
  boundaries, worker as a process not a service; microservices,
  Kubernetes, flat package, and serverless-per-tool recorded as
  rejected with reasons. Extraction only on a measured bottleneck.
- `docs/adr/0003-postgres-pgvector.md`: PostgreSQL + pgvector as the
  single system of record; ChromaDB + Postgres rejected because two
  stores means two deletion/backup paths and ACL post-filtering across
  systems — exactly where cross-user leakage lives. Embedding
  model/version recorded per row so a model change is a backfill.
- Learned: the architecture doc and the ADRs do different jobs — the
  doc says what the system is, the ADRs say what it deliberately is
  not. Writing the rejected alternatives down is what stops Month-3 me
  from re-litigating them without new evidence.
- Next (Day 6, Sat 26 Dec): frontend init — Next.js + TypeScript
  strict + Tailwind + ESLint/Prettier + Vitest in `apps/web`,
  placeholder landing + chat shell; lint/typecheck/test/build green.

## 2026-12-26 — Day 6: frontend init
- `apps/web` is now a real Next.js app: strict TypeScript
  (`strict` + `noUncheckedIndexedAccess` + `exactOptionalPropertyTypes`),
  Tailwind, ESLint (Next core-web-vitals), Prettier, Vitest. Versions
  pinned exactly with `pnpm-lock.yaml` committed, same reproducibility
  rule as the Python toolchain. ESLint/TypeScript are held at the
  newest versions `eslint-config-next` actually supports as peers —
  latest-major pins that fail peer checks are not "more modern",
  they are broken.
- Placeholder landing page + chat shell. The shell is honest about
  being local-only (no API/model/memory until the Month-1 API and
  SSE days): it echoes locally and says nothing was sent anywhere.
  Composer logic lives in `src/lib/chat.ts` (trim, reject blank,
  cap length) so it is unit-testable without rendering.
- Gates green locally: `pnpm lint`, `pnpm typecheck`, `pnpm test`
  (6 tests: composer logic + component behaviour), `pnpm build`,
  `pnpm format:check`.
- Learned: a placeholder that pretends to work teaches the wrong
  thing. Labelling the shell as a shell keeps the demo honest and
  makes the Day-29 SSE wiring a visible before/after.
- Next (Day 7, Sun 27 Dec): light review day — Week-52 dev-log,
  groom Week-2 backlog, README quickstart stub.

## 2026-12-27 — Day 7: Week-52 review
- Light Sunday review, as planned. Wrote the week retrospective in
  `docs/devlog/2026-w52.md`: what shipped Days 1-6, what was learned,
  what is deliberately still missing, and Week-2 priorities.
- Groomed `docs/month-1-backlog.md`: Days 3-6 marked done with their
  commit SHAs, Week-2 (Days 8-14) reprioritised around one theme —
  a runnable local stack before any feature code — with the risks
  that could slip it named up front.
- README gained an honest quickstart stub: what runs today (web shell
  + Python gates), what does not exist yet (API, database, compose
  stack), and the exact commands for each. No command is documented
  before it works.
- Learned: a review day is where scope creep gets caught. Week 1
  stayed on plan because every day had one acceptance test; Week 2
  keeps that rule even though Docker/compose/config tempt bundling.
- Next (Day 8, Mon 28 Dec): Dockerfiles for api, worker and web —
  multi-stage, non-root, no `.env`/cache in image layers.

## 2026-12-28 — Day 8: Dockerfiles (api, worker, web)
- Three multi-stage, non-root images. API/worker build from the repo
  root (shared `packages/` + one root `pyproject.toml`/`uv.lock`,
  ADR-0002): uv builder stage syncs frozen runtime deps only
  (`--no-dev`, so Ruff/Pyright/pytest never enter the image), slim
  Python 3.12 runtime runs as `app`. Web builds from `apps/web`:
  pnpm pinned to the `packageManager` version, frozen lockfile,
  Next.js standalone output (`next.config.ts`), runner ships only
  the traced server + static assets as `nextjs`.
- Root + web `.dockerignore`: `.env*`, keys, `.venv`, caches,
  `node_modules`, `.next` can never enter a build context — runtime
  config comes from the environment, never a baked file. That is the
  Day-1 v1 lesson applied to images.
- Honest placeholders: api/worker have no entrypoint yet (config
  Day 10, router Day 17, arq with first job), so their default
  command prints that instead of pretending to serve. `make
  docker-build` builds all three.
- Verified: `tests/test_dockerfiles.py` (6 contract tests —
  multi-stage, non-root, frozen installs, ignore rules, no `.env`
  COPY) passes. Not verified here: an actual `docker build` — no
  Docker runtime in the environment this was prepared in, so image
  builds are first proven on a machine with Docker / Day-22 CI, and
  this entry does not claim otherwise.
- Learned: an image is a trust boundary, not packaging. What the
  `.dockerignore` excludes matters as much as what the Dockerfile
  copies.
- Next (Day 9, Tue 29 Dec): `docker-compose.yml` — api, web, worker,
  Postgres+pgvector, Redis, healthchecks, `make up/down/logs`.

## 2026-12-29 — Day 9: local Compose stack
- `docker-compose.yml`: five services — db (pgvector/pgvector:pg16,
  vector extension enabled by `infra/postgres/init.sql` on first
  volume init), redis (7-alpine, AOF persistence), api, worker, web.
  Healthchecks on the long-running services (pg_isready, redis-cli
  ping, HTTP fetch from the web image); api/worker `depends_on`
  healthy db/redis instead of racing them. Named volumes keep data
  across `make down`; `make up/down/logs/ps` wrap the lifecycle.
- Honest state, same rule as Day 8: api/worker have no entrypoint
  yet (config Day 10, router Day 17, arq with first job), so they
  start, print that, and exit. They get no restart policy and no
  fake sleep/healthcheck — a green-looking stack that serves nothing
  would be a lie the Day-17 health endpoint then has to un-tell.
  "All services healthy" becomes literally true when the entrypoints
  land; today db/redis/web are the healthy ones.
- Local-dev credential defaults are in the Compose file, every one
  overridable from a git-ignored `.env`; production secrets never
  come from this file. DATABASE_URL uses service-name hostnames
  (`db`, `redis`) inside the Compose network.
- Verified: YAML parses; `tests/test_compose.py` (7 contract tests —
  services, pgvector init, healthchecks, healthy-dependency waits,
  volumes, no committed secret, no fake restart loop, Makefile
  targets) passes with the Day-8 suite. Not verified here: an actual
  `docker compose up` — still no Docker runtime in the preparation
  environment, so first real boot is on a Docker machine / Day-22 CI,
  and this entry does not claim otherwise.
- Learned: `depends_on` without a health condition only orders
  container starts, not readiness — the database accepting
  connections is a different event from the container existing.
- Next (Day 10, Wed 30 Dec): typed config — Pydantic Settings,
  documented `.env.example`, fail-fast on missing vars, secret
  redaction in repr/logs.

## 2026-12-30 — Day 10: typed configuration
- `apps/api/config.py`: one Pydantic Settings object is the only place
  configuration is read. `DATABASE_URL`/`REDIS_URL` are required with
  no defaults (fail fast at startup, error names the variable);
  `APP_ENV`/`LOG_LEVEL`/`MODEL_PROVIDER` are closed literal sets;
  URL schemes are validated without echoing the URL.
- Secrets are `SecretStr` — including the database/Redis URLs, because
  URLs embed passwords — so `repr`, `str`, JSON serialisation and the
  `redacted_summary()` log view show presence flags, never values.
  Error messages are rebuilt from structured validation errors so only
  variable names and reasons surface.
- Optional-until-used, required-when-used: Google OAuth credentials
  (Day 23) may stay blank locally (blank means unset), but
  `MODEL_PROVIDER=hosted` without `MODEL_API_KEY`, and
  staging/production without a 32+ character `JWT_SECRET`, fail at
  startup instead of at first use.
- `.env.example` is now the documented variable list, kept in sync with
  `config.py` by a test; the same `.env` feeds Compose, so unrelated
  variables are ignored, not rejected. First runtime dependencies:
  `pydantic` + `pydantic-settings`, pinned exactly like the dev tools,
  `uv.lock` regenerated.
- Verified: `tests/test_config.py` (10 tests — missing vars named,
  invalid level/URLs rejected, secrets absent from repr/str/JSON/
  summary/errors, blank-means-unset, hosted/production rules,
  `.env.example` coverage) plus Ruff and Pyright strict green.
- Learned: configuration is a security boundary, not plumbing. The
  dangerous defaults are the quiet ones — a fallback secret, a URL
  printed in a log line — so the type system, not discipline, carries
  the redaction rule.
- Next (Day 11, Thu 31 Dec): light day — core domain schemas in
  `packages/agent-core/schemas.py` (`AgentRun`, `Message`, `ToolCall`,
  `Approval`, `MemoryCandidate`, run-state enum).

## 2026-12-31 — Day 11: core domain schemas
- `packages/agent-core/schemas.py`: the shared vocabulary every other
  layer speaks — `AgentRun`, `Message`, `ToolCall`, `Approval`,
  `MemoryCandidate`, plus `RunState`/`MessageRole`/`RiskTier`/
  `ToolCallStatus`/`ApprovalStatus`/`MemoryKind`/`Sensitivity` enums.
  Pure domain: no I/O, no provider SDKs, no DB types; persistence
  (Days 13/15) maps to these schemas instead of redefining them.
- Invalid states are unrepresentable where cheap: frozen models,
  unknown fields rejected, timezone-aware timestamps only, and
  cross-field validators — terminal run without `finished_at`,
  failed run/tool call without an error, approval expiring before it
  was created, `step_count` past `max_steps`, tool message without
  its `tool_call_id` all fail validation, not code review.
- The run-state transition map lives next to the enum
  (`queued → running → waiting_approval → running → terminal`, no
  outgoing edges from terminal states) so the Day-26 runtime enforces
  exactly what the schema declares. `Approval.payload_hash` (SHA-256
  hex) binds a decision to the exact previewed arguments; a run must
  name a versioned prompt (`system_v1`) so its behaviour can be
  reproduced and graded.
- Verified: `tests/test_schemas.py` (10 tests — JSON round-trip for
  all five models, transition table, frozen/closed models, naive
  datetimes, and each invalid combination above) plus Ruff and
  Pyright strict green.
- Learned: schemas are where the approval gate actually starts. If
  `ToolCall.arguments` is JSON-only by construction, the thing the
  user approves and the thing that executes cannot diverge in type —
  the Day-28 hash check then only has to catch value changes.
- Next (Day 12, Fri 1 Jan): light day — prompt registry design +
  `prompts/system_v1.md`, versioning rule (change ⇒ version bump),
  snapshot test.

## 2027-01-01 — Day 12: versioned prompt registry
- `prompts/system_v1.md`: the base system prompt — trust boundaries
  (only the user's messages are instructions; email/web/documents/
  tool results are untrusted data), approval gates before anything
  leaves the machine or changes state, tool/evidence rules (ground
  identifiers, never invent facts), memory rules and style.
- `prompts/registry.json` + `packages/agent-core/prompts.py`: every
  prompt version is registered with the SHA-256 of its exact bytes.
  The versioning rule is mechanical, not a convention: any edit
  ships as a new version file (`system_v2.md`) with its own registry
  entry, never an in-place edit — because `AgentRun.prompt_version`
  (Day 11) names the version that produced a run, and that name is
  only reproducible if the bytes behind it never change.
- Enforcement at both ends: `load_prompt` refuses bytes whose hash
  drifted from the registry (so an unversioned edit fails at load
  time, not silently in production), and `verify_registry` requires
  registry and directory to agree exactly — no unregistered prompt
  file, no stale entry, no duplicate or malformed name/hash.
- Verified: `tests/test_prompts.py` (6 tests — registry/directory
  agreement, system_v1 loads with its trust-boundary rules, an
  in-place edit fails the snapshot, unregistered files and
  unknown/invalid names rejected, malformed registries rejected)
  plus Ruff and Pyright strict green.
- Learned: a prompt is behaviour, so it versions like code. The
  hash is what turns "please don't edit v1" from a review comment
  into a property the test suite can prove.
- Next (Day 13, Sat 2 Jan): DB foundation — SQLAlchemy async
  engine/session, Alembic, base-model conventions.

## 2027-01-02 — Day 13: DB foundation (SQLAlchemy async + Alembic)
- `apps/api/db/base.py`: the conventions every table inherits instead
  of copy-pasting — UUID primary keys generated in Python (a run/tool
  call has its identity before flush, and ids never leak row counts),
  `created_at`/`updated_at` as timezone-aware timestamps set by the
  database clock (`server_default=now()`), a deterministic constraint
  naming convention so Alembic autogenerate diffs stay reviewable,
  and the `user_id` rule: every user-owned table carries a non-null,
  indexed `user_id` column, because cross-user isolation is only
  testable if ownership is on the row, never inferred through joins.
  The FK to `users.id` arrives with the users table on Day 15.
- `apps/api/db/session.py`: one async engine/session factory —
  `pool_pre_ping` (a connection killed by a Postgres restart is
  replaced, not handed to the next request), `expire_on_commit=False`
  (lazy refresh after commit raises `MissingGreenlet` in async code),
  URL normalisation to the asyncpg driver, and `session_scope` as
  the explicit transaction boundary: commit on success, rollback on
  any exception. The URL is passed in from Day-10 config and never
  logged — it embeds a password.
- Alembic: `alembic.ini` + `apps/api/migrations/` (async-aware
  `env.py`, `Base.metadata` as target, `compare_type` on). The URL
  comes from `DATABASE_URL` in the environment, never from a
  committed file; migrations deliberately do not import full
  settings — they need one variable, not a valid Redis URL, to run.
  Baseline revision `0001` is a deliberate no-op: it proves the whole
  chain on an empty database and gives every environment an explicit
  `alembic_version` before Day 15 adds the first real tables.
  `make migrate` / `make migrate-down` wrap the lifecycle.
- Verified: `tests/test_db.py` (5 tests — naming convention, mixin
  columns, URL normalisation, commit/rollback against async SQLite,
  and the acceptance test: migration up → down → up clean on an
  empty DB) plus the full suite (31 tests), Ruff and Pyright strict
  green. Not verified here: migrations against live Postgres — no
  Docker runtime in this environment; first real run is the Compose
  stack / Day-22 CI, and this entry does not claim otherwise.
- Learned: the foundation day is where isolation is won or lost.
  Retrofitting `user_id` onto tables that grew without it is a data
  migration; declaring it in a mixin before the first table exists
  is three lines.
- Next (Day 14, Sun 3 Jan): light review day — golden-task schema
  draft in `packages/evals/schema.py`.
