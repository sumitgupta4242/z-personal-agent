# packages/agent-core — bounded agent runtime

Owns: core domain schemas (`AgentRun`, `Message`, `ToolCall`, `Approval`,
`MemoryCandidate`), the bounded state-machine runtime (max steps / time /
budget), context builder with token budgets, prompt registry.

Rule: no I/O, no provider SDKs, no DB here — pure, unit-testable logic.
Status: schemas landed Day 11 (`schemas.py` — frozen, closed models,
timezone-aware timestamps, run-state transition map); prompt registry
landed Day 12 (`prompts.py` + `prompts/registry.json` — hash-pinned
versions, in-place edits refused); runtime Day 26.
