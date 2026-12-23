.DEFAULT_GOAL := help
.PHONY: help tree

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'
	@echo ""
	@echo "Day 3 scaffold: lint/typecheck/test arrive Day 4 (Python tooling),"
	@echo "up/down/logs arrive Day 9 (Docker Compose)."

tree: ## Show the monorepo layout
	@find apps packages workers infra docs -maxdepth 2 -type d | sort
