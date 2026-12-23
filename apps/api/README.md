# apps/api — FastAPI service

Owns: HTTP API (`/api/v1`), auth/sessions, conversation CRUD, SSE run
streaming, typed config, structured logging, DB models/migrations.
Modular monolith: domain logic lives in `packages/`, this app wires it
to HTTP and persistence.

Status: scaffold only (Day 3). Python tooling lands Day 4, config Day 10.
