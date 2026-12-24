.DEFAULT_GOAL := help
.PHONY: help tree install lint format typecheck test check

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'
	@echo ""
	@echo "up/down/logs arrive Day 9 (Docker Compose)."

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
