# ADR-0001: Build v2 in a new repository

- **Status:** Accepted
- **Date:** 2026-12-22 (Day 2; decision taken 2026-12-19, recorded here)
- **Deciders:** Sumit Gupta

## Context

Z AI-Agent (v1) is a working prototype: a Streamlit UI driving a local
Ollama model with 28 Google Workspace tools (Day-1 audit,
`docs/migration-from-v1.md`). The audit found no persistent memory, no
retrieval, no approval gates on write tools (send / delete /
make-public), no evaluation harness, and OAuth credential material that
was removed in a later commit but still exists in v1's public history.

V2 is a different kind of system: a FastAPI backend + arq worker +
Next.js frontend, PostgreSQL/pgvector + Redis, a bounded agent runtime,
a typed tool registry, a policy/approval engine, tiered memory separate
from hybrid RAG, provider-independent model routing, and a Harbor-style
golden-task evaluation harness. Guiding rule: **the LLM proposes;
deterministic code validates, authorises, executes, and records.**

## Decision

Build v2 in a new public repository, `z-personal-agent`. Keep
`Z-ai-agent` public as the v1 prototype and link the two repositories
both ways. Port from v1 only deliberately: Google Workspace tool
knowledge, token-optimisation lessons, and behaviours worth preserving
as golden-task seeds. Nothing from v1's history — code, credentials, or
data — is copied into v2.

## Alternatives considered

- **Evolve v1 in place.** Rejected: months of hard-to-review refactor
  commits on a prototype structure, and it inherits v1's history risk
  (credential material in old commits, unclear dataset licences, dead
  dependencies) into the production codebase.
- **Private v2 repo, publish at launch.** Rejected: building in public
  gives a verifiable daily record and a clearer v1 → v2 engineering
  story for recruiters and interviewers; the demo will use synthetic
  data only, so public code does not mean public personal data.
- **Microservices / Kubernetes from day one.** Rejected as resume
  theatre at this scale; a modular monolith is the Month-1 shape
  (recorded separately in ADR-0002, Day 5).

## Consequences

- Clean production boundaries from the first commit; a recruiter can
  read the repo in a 60-second scan.
- The v1 → v2 story is explicit: prototype, audit, then a production
  design that fixes the audit's findings in order (policy before write
  tools, evals from Month 1, cost/latency measured from day one).
- Cost: v1 and v2 READMEs must stay cross-linked and honest about what
  each is; selected v1 knowledge is re-implemented, not copied, which
  is slower but deliberate.
- Monthly release tags `v0.1.0` → `v1.0.0` mark real milestones on
  this repo; v1 receives no v2 work.
