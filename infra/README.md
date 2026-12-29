# infra — deployment

Owns: Dockerfiles, Docker Compose (local + prod), Caddy/reverse proxy,
CI definitions' deploy side, environment separation. Secrets via
environment only — never committed, never baked into images.

Status: Dockerfiles landed Day 8; `docker-compose.yml` (repo root)
landed Day 9 — api, web, worker, Postgres+pgvector, Redis, with
healthchecks on the long-running services and `make up/down/logs/ps`.
`postgres/init.sql` enables the pgvector extension on first volume
initialisation. Staging deploy is Day 34 (host/cost needs Sumit's
approval first).
