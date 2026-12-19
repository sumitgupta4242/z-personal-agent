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
