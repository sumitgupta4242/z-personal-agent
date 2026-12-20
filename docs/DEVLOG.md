# Dev Log

## 2026-12-19 — Kickoff: v2 repo created
- Decision: new repo `z-personal-agent`; Z AI-Agent stays public as v1.
  Clean production boundaries, no inherited secrets/licence risk, and a
  clearer v1 → v2 engineering story.
- 180-day execution plan written: Day 1 Mon 21 Dec 2026 (v1 audit),
  Day 180 Fri 18 Jun 2027 (v1.0.0 launch). One meaningful commit/day.
- Architecture: modular monolith — FastAPI + arq + Next.js +
  PostgreSQL/pgvector + Redis; custom bounded state-machine orchestrator;
  typed tool registry; approval gates; tiered memory; hybrid RAG;
  Harbor-style golden-task evals.
- Next (Day 1, Mon 21 Dec): audit v1 (secrets scan, licences,
  keep/discard) and write the migration plan.

## 2026-12-20 — Pre-Day-1: v1 audit preparation
- Wrote `docs/v1-audit-checklist.md`: scope and acceptance bar for the
  Day-1 audit of Z AI-Agent (v1) — full-history secret scan, dependency/
  licence inventory, keep/discard table, behaviours to preserve as
  golden-task seeds.
- Noted from v1 history that a past commit removed sensitive OAuth
  credentials, so the audit must scan history, not just HEAD, and nothing
  from v1 history gets copied into v2.
- Learned: preparation is part of the design — deciding the keep/discard
  criteria before reading v1 code keeps the audit honest instead of
  rationalising whatever is already there.
- Next (Day 1, Mon 21 Dec): run the audit against the checklist and write
  `docs/migration-from-v1.md`.
