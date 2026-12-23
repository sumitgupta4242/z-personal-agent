# infra — deployment

Owns: Dockerfiles, Docker Compose (local + prod), Caddy/reverse proxy,
CI definitions' deploy side, environment separation. Secrets via
environment only — never committed, never baked into images.

Status: scaffold only (Day 3). Dockerfiles Day 8, Compose Day 9,
staging deploy Day 34 (host/cost needs Sumit's approval first).
