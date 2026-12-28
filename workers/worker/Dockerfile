# syntax=docker/dockerfile:1
# Worker image (Day 8). Build from the repo root:
#   docker build -f workers/worker/Dockerfile -t z-personal-agent-worker .
# Same codebase and lockfile as the API, different process — the
# worker is a process in the modular monolith, not a separate service
# with its own dependency set (ADR-0002).

# --- Builder: resolve runtime dependencies only, from the lockfile ---
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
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
COPY --chown=app:app workers/worker ./workers/worker
COPY --chown=app:app packages ./packages
USER app
# No EXPOSE: the worker takes jobs from Redis (Day 9 Compose), it
# serves no HTTP. Honest placeholder until the arq entrypoint lands
# with the first real job — the image builds and says so.
CMD ["python", "-c", "print('z-personal-agent worker: image OK, arq entrypoint lands with first job')"]
