# apps/api — FastAPI service

Owns: HTTP API (`/api/v1`), auth/sessions, conversation CRUD, SSE run
streaming, typed config, structured logging, DB models/migrations.
Modular monolith: domain logic lives in `packages/`, this app wires it
to HTTP and persistence.

Status: typed config landed Day 10 (`config.py` — Pydantic Settings,
fail-fast on missing/invalid variables, secrets masked in repr/logs;
see `.env.example`); DB foundation landed Day 13 (`db/` — SQLAlchemy
async engine/session, base-model conventions: UUID ids, DB-clock
timestamps, the `user_id` rule; Alembic in `migrations/`, baseline
revision 0001, `make migrate` / `make migrate-down`). First tables
Day 15, HTTP router Day 17 — no entrypoint yet.
