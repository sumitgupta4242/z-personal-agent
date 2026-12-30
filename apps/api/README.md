# apps/api — FastAPI service

Owns: HTTP API (`/api/v1`), auth/sessions, conversation CRUD, SSE run
streaming, typed config, structured logging, DB models/migrations.
Modular monolith: domain logic lives in `packages/`, this app wires it
to HTTP and persistence.

Status: typed config landed Day 10 (`config.py` — Pydantic Settings,
fail-fast on missing/invalid variables, secrets masked in repr/logs;
see `.env.example`). No HTTP entrypoint yet: DB Day 13, router Day 17.
