# Z Personal Agent

**Personal AI agent with persistent memory, hybrid RAG and typed tool use.**

Production-ready v2 of [Z AI-Agent](https://github.com/sumitgupta4242/Z-ai-agent)
(v1: Streamlit + local Ollama prototype controlling Google Workspace
through 28 tools). V1 proved the idea; the Day-1 audit
(`docs/migration-from-v1.md`) recorded its limits — no memory, no
retrieval, no approval gates, no evaluation. V2 rebuilds it as a
platform: a bounded agent runtime, approval gates before any write
action, tiered long-term memory separate from document RAG,
provider-independent model routing with cost caps, and a Harbor-style
golden-task evaluation harness.

Built in public over 180 days (21 Dec 2026 – 18 Jun 2027), one meaningful
commit a day. See `docs/ROADMAP.md`, `docs/DEVLOG.md`,
`docs/month-1-backlog.md` and `docs/adr/0001-new-repo.md`.

## Stack
FastAPI + arq worker · Next.js · PostgreSQL + pgvector · Redis ·
structured logging / OpenTelemetry · Docker · CI with eval smoke tests

## Status
🚧 Month 1 — foundations. Monthly tags `v0.1.0` → `v1.0.0`.

## Author
Sumit Gupta — [GitHub](https://github.com/sumitgupta4242) ·
[LinkedIn](https://linkedin.com/in/sumit-gupta-877666253)
