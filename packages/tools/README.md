# packages/tools — typed tool registry

Owns: tool manifests and validation, risk tiers, the policy engine and
approval gate, and tool implementations (read tools first).

Rule (from the Day-1 v1 audit): no write tool ships before the Day-28
approval gate exists and is tested.
Status: scaffold only (Day 3). Registry lands Day 27, policy Day 28.
