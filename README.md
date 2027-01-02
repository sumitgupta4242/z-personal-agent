# Z Personal Agent

**Personal AI agent with persistent memory, hybrid RAG and typed tool use.**

Production-ready v2 of [Z AI-Agent](https://github.com/sumitgupta4242/Z-ai-agent)
(v1: Streamlit + local Ollama prototype controlling Google Workspace
through 28 tools). V1 proved the idea; the Day-1 audit
(`docs/migration-from-v1.md`) recorded its limits — no memory, no
retrieval, no approval gates, no evaluation. V2 rebuilds it as a
platform: a bounded agent runtime, approval gates before any write
action, tiered long-term memory separate from document RAG,
provider-independent model routing with cost caps, and a Harbor-style
golden-task evaluation harness.

Built in public over 180 days (21 Dec 2026 – 18 Jun 2027), one meaningful
commit a day. See `docs/ROADMAP.md`, `docs/DEVLOG.md`,
`docs/month-1-backlog.md` and `docs/adr/0001-new-repo.md`.

## Layout
```
apps/web            Next.js chat UI (Day 6)
apps/api            FastAPI service — /api/v1, auth, SSE runs
packages/agent-core Bounded state-machine runtime, schemas, context
packages/model-providers  Provider interface, fake + hosted adapters
packages/tools      Typed tool registry, policy + approval gate
packages/evals      Golden-task harness (30 -> 350-400 tasks)
workers/worker      arq jobs: memory extraction, ingestion
infra/              Docker, Compose, deploy
```
Each package README states its ownership and rules. `make help` lists
the available commands.

## Quickstart (honest stub — Week 2 state)
The local stack exists; the product inside it is still being built.
Typed config landed Day 10 (`apps/api/config.py`, validated against
`.env.example`), core domain schemas Day 11
(`packages/agent-core/schemas.py`) and the versioned prompt registry
Day 12 (`prompts/system_v1.md`, hash-pinned in `prompts/registry.json`)
and the DB foundation Day 13 (`apps/api/db/` — SQLAlchemy async
engine/session, Alembic baseline, `make migrate`); there is no API
entrypoint or model call yet (first tables Day 15, API router Day 17). Commands below are only ones that work
at this commit.

Full local stack (Docker Compose, Day 9):
```bash
make up     # build + start api, web, worker, Postgres+pgvector, Redis
make ps     # status + health (db, redis, web report healthy)
make logs   # follow logs
make down   # stop; named volumes/data are kept
```
Web shell: http://localhost:3000. Honest limitation: api/worker
images build and start, then exit printing that their entrypoint has
not landed yet — they are not restart-looped or faked. Postgres
(pgvector extension enabled on first init) and Redis (AOF) persist
in named volumes. Local-dev credential defaults live in
`docker-compose.yml`; override them in a local `.env`.

Web shell (Next.js, local-only echo — nothing is sent anywhere):
```bash
cd apps/web
pnpm install
pnpm dev        # landing page + chat shell
pnpm lint && pnpm typecheck && pnpm test && pnpm build
```

Python gates (repo root, Python 3.12 via [uv](https://docs.astral.sh/uv/)):
```bash
make install    # uv sync + pre-commit hooks (Ruff, Gitleaks, ...)
make check      # lint (Ruff) + typecheck (Pyright strict) + test (pytest)
```

One root `pyproject.toml` sets the bar for the whole monorepo; dev tools
are pinned there and in `uv.lock`. Day 8 added the three images
(`make docker-build`: api, worker, web — multi-stage, non-root),
Day 9 wired them into `docker-compose.yml` with Postgres+pgvector
and Redis, and Day 10 added fail-fast typed configuration with
secret redaction (copy `.env.example` to `.env` for local runs), and
Day 11 defined the core domain schemas (`AgentRun`, `Message`,
`ToolCall`, `Approval`, `MemoryCandidate`) in `packages/agent-core/`,
Day 12 added the prompt registry: prompts are versioned files
(`prompts/system_v1.md`) pinned by SHA-256 in `prompts/registry.json`,
so any edit ships as a new version, never in place, and Day 13 laid
the DB foundation: SQLAlchemy async engine/session with explicit
transaction boundaries (`session_scope`), base-model conventions
(UUID ids, timezone-aware DB-clock timestamps, non-null indexed
`user_id` on every user-owned table, deterministic constraint names),
and Alembic migrations (`alembic.ini` + `apps/api/migrations/`,
baseline revision 0001; the URL comes from `DATABASE_URL`, never from
a committed file).

## Stack
FastAPI + arq worker · Next.js · PostgreSQL + pgvector · Redis ·
structured logging / OpenTelemetry · Docker · CI with eval smoke tests

## Status
🚧 Month 1 — foundations (Week 1 done: audit, scaffold, tooling,
architecture, web shell; see `docs/devlog/2026-w52.md`).
Monthly tags `v0.1.0` → `v1.0.0`.

## Author
Sumit Gupta — [GitHub](https://github.com/sumitgupta4242) ·
[LinkedIn](https://linkedin.com/in/sumit-gupta-877666253)
