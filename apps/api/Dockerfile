# syntax=docker/dockerfile:1
# API image (Day 8). Build from the repo root:
#   docker build -f apps/api/Dockerfile -t z-personal-agent-api .
# The root context is deliberate: the API shares packages/ and the one
# root pyproject/uv.lock with the worker (modular monolith, ADR-0002).

# --- Builder: resolve runtime dependencies only, from the lockfile ---
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
# Dependencies first, so source edits do not bust the dependency layer.
# --no-dev keeps Ruff/Pyright/pytest out of the runtime image;
# --no-install-project because the root is not an installable package
# (pyproject: [tool.uv] package = false) — apps/packages ship as source.
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# --- Runtime: slim, non-root, no build tooling, no caches ---
FROM python:3.12-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"
RUN groupadd --system app && useradd --system --gid app --home /app app
WORKDIR /app
COPY --from=builder --chown=app:app /app/.venv /app/.venv
COPY --chown=app:app apps/api ./apps/api
COPY --chown=app:app packages ./packages
USER app
EXPOSE 8000
# Honest placeholder: there is no API entrypoint yet (typed config
# Day 10, health/router Day 17). The image builds and states that,
# instead of pretending to serve. Replace with the real server
# command on the day the entrypoint lands.
CMD ["python", "-c", "print('z-personal-agent api: image OK, entrypoint lands Day 10-17')"]
