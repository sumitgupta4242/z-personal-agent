# packages/agent-core — bounded agent runtime

Owns: core domain schemas (`AgentRun`, `Message`, `ToolCall`, `Approval`,
`MemoryCandidate`), the bounded state-machine runtime (max steps / time /
budget), context builder with token budgets, prompt registry.

Rule: no I/O, no provider SDKs, no DB here — pure, unit-testable logic.
Status: scaffold only (Day 3). Schemas land Day 11, runtime Day 26.
