"""Day-8 contract tests: the Docker image rules, pinned.

CI gains a real Docker build on Day 22; until then these tests pin
the properties Day 8 actually shipped — multi-stage builds, a
non-root runtime user, lockfile-frozen installs, dev tooling kept
out of runtime images, and `.env`/caches excluded from every build
context — so a later edit cannot quietly reintroduce root, a baked
secret, or an unpinned install.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DOCKERFILES = {
    "api": ROOT / "apps" / "api" / "Dockerfile",
    "worker": ROOT / "workers" / "worker" / "Dockerfile",
    "web": ROOT / "apps" / "web" / "Dockerfile",
}


def _text(path: Path) -> str:
    return path.read_text()


def test_every_image_is_multi_stage_and_non_root() -> None:
    for name, path in DOCKERFILES.items():
        text = _text(path)
        assert text.count("FROM ") >= 2, f"{name}: not multi-stage"
        assert "USER " in text, f"{name}: no USER directive"
        assert "USER root" not in text, f"{name}: runs as root"


def test_python_images_install_frozen_runtime_deps_only() -> None:
    for name in ("api", "worker"):
        text = _text(DOCKERFILES[name])
        assert "uv sync --frozen --no-dev" in text, name
        assert "python:3.12-slim" in text, name


def test_web_image_uses_pinned_pnpm_and_standalone_output() -> None:
    text = _text(DOCKERFILES["web"])
    assert "pnpm@12.31.0" in text
    assert "pnpm install --frozen-lockfile" in text
    assert ".next/standalone" in text
    assert 'output: "standalone"' in _text(ROOT / "apps" / "web" / "next.config.ts")


def test_no_env_or_cache_enters_a_build_context() -> None:
    root_ignore = _text(ROOT / ".dockerignore")
    for entry in (".env", ".venv", "__pycache__", "node_modules", ".next"):
        assert entry in root_ignore, f"root .dockerignore misses {entry}"
    web_ignore = _text(ROOT / "apps" / "web" / ".dockerignore")
    for entry in (".env", "node_modules", ".next"):
        assert entry in web_ignore, f"web .dockerignore misses {entry}"


def test_no_dockerfile_copies_env_files() -> None:
    for name, path in DOCKERFILES.items():
        for line in _text(path).splitlines():
            stripped = line.strip()
            if stripped.startswith("COPY"):
                assert ".env" not in stripped, f"{name}: {stripped}"


def test_makefile_builds_all_three_images() -> None:
    makefile = _text(ROOT / "Makefile")
    assert "docker-build:" in makefile
    for image in ("z-personal-agent-api", "z-personal-agent-worker", "z-personal-agent-web"):
        assert image in makefile, image
