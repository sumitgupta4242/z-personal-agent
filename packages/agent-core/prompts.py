"""Day-12 prompt registry: versioned prompts, hash-pinned.

A prompt is behaviour, so it is versioned like code. Every prompt
lives in ``prompts/<name>_v<N>.md`` and is registered in
``prompts/registry.json`` with the SHA-256 of its exact bytes. The
rule is simple: **any edit to a prompt means a new version file**
(``system_v2.md``) plus a registry entry — never an in-place edit of
a version a past run already named. ``AgentRun.prompt_version``
(Day 11) records which version produced a run, so a run stays
reproducible and gradable only if that version's bytes never change.

This module is the enforcement point: loading a prompt verifies its
bytes against the registry hash and refuses drift, so an unversioned
edit fails loudly at load time and in the snapshot test instead of
silently changing agent behaviour.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import cast

# Same shape AgentRun.prompt_version accepts (Day 11 schemas).
PROMPT_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*_v[0-9]+$")
REGISTRY_FILENAME = "registry.json"


class PromptRegistryError(ValueError):
    """Registry or prompt bytes do not match the versioning rule."""


@dataclass(frozen=True)
class PromptEntry:
    """One registered, immutable prompt version."""

    name: str  # e.g. "system_v1" — the value runs record
    sha256: str  # hex digest of the file's exact bytes
    description: str


@dataclass(frozen=True)
class LoadedPrompt:
    entry: PromptEntry
    text: str


def prompt_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_registry(raw: str) -> dict[str, PromptEntry]:
    """Validate registry JSON into entries keyed by prompt name."""
    try:
        parsed: object = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PromptRegistryError(f"registry is not valid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise PromptRegistryError("registry must be an object with a 'prompts' list")
    data = cast(dict[str, object], parsed)
    raw_prompts = data.get("prompts")
    if not isinstance(raw_prompts, list):
        raise PromptRegistryError("registry must be an object with a 'prompts' list")

    entries: dict[str, PromptEntry] = {}
    for raw_item in cast(list[object], raw_prompts):
        if not isinstance(raw_item, dict):
            raise PromptRegistryError("each registry entry must be an object")
        item = cast(dict[str, object], raw_item)
        name = item.get("name")
        sha256 = item.get("sha256")
        description = item.get("description", "")
        if not isinstance(name, str) or not PROMPT_NAME_RE.match(name):
            raise PromptRegistryError(f"invalid prompt name: {name!r}")
        if name in entries:
            raise PromptRegistryError(f"duplicate prompt name: {name}")
        if not isinstance(sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", sha256):
            raise PromptRegistryError(f"{name}: sha256 must be 64 lowercase hex chars")
        if not isinstance(description, str) or not description.strip():
            raise PromptRegistryError(f"{name}: description is required")
        entries[name] = PromptEntry(name=name, sha256=sha256, description=description)
    if not entries:
        raise PromptRegistryError("registry has no prompts")
    return entries


def load_registry(prompts_dir: Path) -> dict[str, PromptEntry]:
    registry_path = prompts_dir / REGISTRY_FILENAME
    if not registry_path.is_file():
        raise PromptRegistryError(f"missing {registry_path}")
    return parse_registry(registry_path.read_text(encoding="utf-8"))


def load_prompt(prompts_dir: Path, name: str) -> LoadedPrompt:
    """Load one prompt, refusing bytes that drifted from the registry.

    A hash mismatch means someone edited a published version in
    place; the fix is a new version file, not a registry rewrite.
    """
    if not PROMPT_NAME_RE.match(name):
        raise PromptRegistryError(f"invalid prompt name: {name!r}")
    entries = load_registry(prompts_dir)
    entry = entries.get(name)
    if entry is None:
        raise PromptRegistryError(f"prompt not registered: {name}")
    path = prompts_dir / f"{name}.md"
    if not path.is_file():
        raise PromptRegistryError(f"registered prompt file missing: {path}")
    data = path.read_bytes()
    actual = prompt_sha256(data)
    if actual != entry.sha256:
        raise PromptRegistryError(
            f"{name} bytes do not match registry hash "
            f"(expected {entry.sha256}, got {actual}); "
            "publish a new version instead of editing in place"
        )
    return LoadedPrompt(entry=entry, text=data.decode("utf-8"))


def verify_registry(prompts_dir: Path) -> dict[str, PromptEntry]:
    """Check registry and directory agree exactly, hashes included.

    Every ``*.md`` file must be registered and every entry must have
    its file, so neither an unregistered prompt nor a stale entry
    can slip through. Returns the verified entries.
    """
    entries = load_registry(prompts_dir)
    on_disk = {path.stem for path in prompts_dir.glob("*.md")}
    unregistered = sorted(on_disk - entries.keys())
    if unregistered:
        raise PromptRegistryError(f"prompt files not in registry: {unregistered}")
    for name in entries:
        load_prompt(prompts_dir, name)
    return entries
