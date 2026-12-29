"""Day-9 contract tests: the local Compose stack, pinned.

No Docker runtime is assumed here (CI gains a real build on Day 22),
so these tests pin the properties Day 9 actually shipped in
docker-compose.yml: all five services present, db/redis/web carry
healthchecks, api/worker wait for healthy dependencies instead of
racing them, data survives in named volumes, local-only default
credentials are overridable, and no real secret is committed.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPOSE = (ROOT / "docker-compose.yml").read_text()


def test_all_five_services_present() -> None:
    for service in ("db", "redis", "api", "worker", "web"):
        assert f"\n  {service}:\n" in COMPOSE, service


def test_db_is_pgvector_with_extension_init() -> None:
    assert "image: pgvector/pgvector:pg16" in COMPOSE
    assert "/docker-entrypoint-initdb.d/01-pgvector.sql:ro" in COMPOSE
    init_sql = (ROOT / "infra" / "postgres" / "init.sql").read_text()
    assert "CREATE EXTENSION IF NOT EXISTS vector" in init_sql


def test_long_running_services_have_healthchecks() -> None:
    # db (pg_isready), redis (ping), web (HTTP fetch). api/worker
    # healthchecks arrive with their entrypoints (Days 10-17).
    assert COMPOSE.count("healthcheck:") == 3
    assert "pg_isready" in COMPOSE
    assert '"redis-cli", "ping"' in COMPOSE
    assert "fetch('http://localhost:3000')" in COMPOSE


def test_api_and_worker_wait_for_healthy_dependencies() -> None:
    assert COMPOSE.count("condition: service_healthy") == 4
    assert "DATABASE_URL" in COMPOSE
    assert "@db:5432/" in COMPOSE
    assert "REDIS_URL: redis://redis:6379/0" in COMPOSE


def test_data_survives_in_named_volumes() -> None:
    assert "postgres-data:/var/lib/postgresql/data" in COMPOSE
    assert "redis-data:/data" in COMPOSE
    assert "--appendonly" in COMPOSE


def test_no_committed_secret_and_no_fake_restart_loop() -> None:
    # Local-dev defaults only, every one overridable from .env.
    assert "${POSTGRES_PASSWORD:-zagent_local}" in COMPOSE
    for marker in ("sk-", "ghp_", "AKIA", "BEGIN PRIVATE KEY"):
        assert marker not in COMPOSE, marker
    # api/worker placeholders exit on purpose; only the three real
    # long-running services restart.
    assert COMPOSE.count("restart: unless-stopped") == 3


def test_makefile_wraps_compose_lifecycle() -> None:
    makefile = (ROOT / "Makefile").read_text()
    for target in ("up:", "down:", "logs:", "ps:"):
        assert target in makefile, target
    assert "docker compose up --build -d" in makefile
    assert "docker compose down" in makefile
    # down must not silently delete the developer's data.
    assert "down -v" not in makefile
