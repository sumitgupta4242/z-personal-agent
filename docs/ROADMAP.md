# Z AI-Agent v2 — 6-Month Production Roadmap

Owner: Sumit Gupta · Dec 2026 – Jun 2027 · One meaningful commit every day

Goal: evolve Z AI-Agent from a working prototype into a production-ready
personal AI agent — memory, tools, evaluation, security, deployment — and
document the journey in public.

## Months
1. **Foundations** — FastAPI + React, streaming chat, Postgres, Docker, CI
2. **Memory & RAG** — embeddings, vector store, long-term memory, doc Q&A
3. **Tools & Agents** — tool-calling, Gmail/Calendar, multi-step planning
   with human approval before external actions
4. **Own model** — LoRA fine-tune of a small open model + evaluation report
5. **Product polish** — voice, accounts, reminders, daily briefing, GitHub tools
6. **Launch** — public deployment, demo video, case study, security review

## Production-ready bar
Auth + RBAC · typed APIs · tests + CI · structured logging · eval harness ·
rate limits · secrets via env · Dockerised deploy · README + architecture docs

## Daily system
Every day: one scoped task, tests where code changes, a clear commit
message, and a dev-log entry in `docs/DEVLOG.md`. No empty commits.
