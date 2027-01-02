.DEFAULT_GOAL := help
.PHONY: help tree install lint format typecheck test check docker-build up down logs ps migrate migrate-down

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'
	@echo ""

tree: ## Show the monorepo layout
	@find apps packages workers infra docs -maxdepth 2 -type d | sort

install: ## Sync the dev toolchain (uv) and install pre-commit hooks
	uv sync
	uv run pre-commit install

lint: ## Ruff lint + format check
	uv run ruff check apps packages workers tests
	uv run ruff format --check apps packages workers tests

format: ## Auto-fix lint issues and format
	uv run ruff check --fix apps packages workers tests
	uv run ruff format apps packages workers tests

typecheck: ## Pyright (strict)
	uv run pyright

test: ## pytest
	uv run pytest

check: lint typecheck test ## All gates: lint + typecheck + test

migrate: ## Apply DB migrations to head (needs DATABASE_URL, Day 13)
	uv run alembic upgrade head

migrate-down: ## Roll DB migrations back to an empty database
	uv run alembic downgrade base

docker-build: ## Build api, worker and web images (Day 8)
	docker build -f apps/api/Dockerfile -t z-personal-agent-api .
	docker build -f workers/worker/Dockerfile -t z-personal-agent-worker .
	docker build -t z-personal-agent-web apps/web

up: ## Start the local stack (api, web, worker, Postgres+pgvector, Redis)
	docker compose up --build -d
	@echo "web http://localhost:3000 · api http://localhost:8000 · make ps for health"

down: ## Stop the local stack (named volumes/data are kept)
	docker compose down

logs: ## Follow logs from all services
	docker compose logs -f

ps: ## Show service status and health
	docker compose ps
