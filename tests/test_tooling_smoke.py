"""Day-4 smoke tests: the toolchain contract itself.

The packages are still empty (first real code: Day 10 config, Day 11
schemas), so these tests pin the things Day 4 actually shipped — a
parseable pyproject with the strict gates configured, and Makefile
targets that run them. They fail loudly if someone quietly loosens
the bar instead of fixing the code.
"""

import tomllib
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parent.parent


def _table(data: dict[str, object], key: str) -> dict[str, object]:
    value = data[key]
    assert isinstance(value, dict)
    return cast("dict[str, object]", value)


def _pyproject() -> dict[str, object]:
    with (ROOT / "pyproject.toml").open("rb") as fh:
        return cast("dict[str, object]", tomllib.load(fh))


def test_python_floor_is_312() -> None:
    project = _table(_pyproject(), "project")
    assert project["requires-python"] == ">=3.12"
    assert (ROOT / ".python-version").read_text().strip() == "3.12"


def test_dev_toolchain_is_pinned() -> None:
    groups = _table(_pyproject(), "dependency-groups")
    dev = groups["dev"]
    assert isinstance(dev, list)
    deps = [str(dep) for dep in cast("list[object]", dev)]
    assert {dep.split("==")[0] for dep in deps} == {
        "pre-commit",
        "pyright",
        "pytest",
        "ruff",
    }
    assert all("==" in dep for dep in deps), "dev tools must be pinned"


def test_pyright_is_strict() -> None:
    pyright = _table(_table(_pyproject(), "tool"), "pyright")
    assert pyright["typeCheckingMode"] == "strict"


def test_makefile_exposes_the_gates() -> None:
    makefile = (ROOT / "Makefile").read_text()
    for target in ("lint:", "typecheck:", "test:"):
        assert target in makefile


def test_gitleaks_hook_is_configured() -> None:
    config = (ROOT / ".pre-commit-config.yaml").read_text()
    assert "gitleaks" in config
