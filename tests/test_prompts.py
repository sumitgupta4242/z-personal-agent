"""Day-12 snapshot tests: versioned prompt registry.

Acceptance from the plan: the snapshot test fails on an unversioned
prompt edit. The registry pins each prompt version's SHA-256, so
editing ``prompts/system_v1.md`` without publishing ``system_v2``
breaks these tests — that failure is the versioning rule working.
"""

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = ROOT / "prompts"


def _load_prompts_module() -> ModuleType:
    # packages/agent-core is not an installable package yet; load by
    # path, as with schemas.py, until packaging lands.
    path = ROOT / "packages" / "agent-core" / "prompts.py"
    spec = importlib.util.spec_from_file_location("agent_core_prompts", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["agent_core_prompts"] = module
    spec.loader.exec_module(module)
    return module


prompts = _load_prompts_module()


def test_registry_and_directory_agree() -> None:
    entries = prompts.verify_registry(PROMPTS_DIR)
    assert set(entries) == {"system_v1"}


def test_system_v1_loads_and_states_trust_boundaries() -> None:
    loaded = prompts.load_prompt(PROMPTS_DIR, "system_v1")
    assert loaded.entry.name == "system_v1"
    assert "untrusted data" in loaded.text
    assert "approval" in loaded.text


def test_unversioned_edit_fails_snapshot(tmp_path: Path) -> None:
    copied = tmp_path / "prompts"
    shutil.copytree(PROMPTS_DIR, copied)
    edited = copied / "system_v1.md"
    edited.write_text(edited.read_text(encoding="utf-8") + "\nOne quiet edit.\n")
    with pytest.raises(prompts.PromptRegistryError, match="new version"):
        prompts.load_prompt(copied, "system_v1")


def test_unregistered_prompt_file_rejected(tmp_path: Path) -> None:
    copied = tmp_path / "prompts"
    shutil.copytree(PROMPTS_DIR, copied)
    (copied / "planner_v1.md").write_text("# Planner\n", encoding="utf-8")
    with pytest.raises(prompts.PromptRegistryError, match="not in registry"):
        prompts.verify_registry(copied)


def test_unknown_and_invalid_names_rejected() -> None:
    with pytest.raises(prompts.PromptRegistryError, match="not registered"):
        prompts.load_prompt(PROMPTS_DIR, "system_v99")
    for bad in ("../system_v1", "System_v1", "system", "system_v1.md", ""):
        with pytest.raises(prompts.PromptRegistryError, match="invalid prompt name"):
            prompts.load_prompt(PROMPTS_DIR, bad)


def test_malformed_registry_rejected() -> None:
    bad_registries = [
        "not json",
        json.dumps({"prompts": []}),
        json.dumps({"prompts": [{"name": "system_v1", "sha256": "xyz", "description": "x"}]}),
        json.dumps({"prompts": [{"name": "system_v1", "sha256": "a" * 64, "description": "  "}]}),
        json.dumps(
            {
                "prompts": [
                    {"name": "system_v1", "sha256": "a" * 64, "description": "x"},
                    {"name": "system_v1", "sha256": "b" * 64, "description": "y"},
                ]
            }
        ),
    ]
    for raw in bad_registries:
        with pytest.raises(prompts.PromptRegistryError):
            prompts.parse_registry(raw)
