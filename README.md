# Z Personal Agent

**Personal AI agent with persistent memory, hybrid RAG and typed tool use.**

Production-ready v2 of [Z AI-Agent](https://github.com/sumitgupta4242/Z-ai-agent)
(v1: LangChain/RAG prototype over Google Workspace + Telegram). V1 proved the
idea; v2 rebuilds it as a platform: a bounded agent runtime, approval gates
before any write action, tiered long-term memory separate from document RAG,
provider-independent model routing with cost caps, and a Harbor-style
golden-task evaluation harness.

Built in public over 180 days (21 Dec 2026 – 18 Jun 2027), one meaningful
commit a day. See `docs/ROADMAP.md` and `docs/DEVLOG.md`.

## Stack
FastAPI + arq worker · Next.js · PostgreSQL + pgvector · Redis ·
structured logging / OpenTelemetry · Docker · CI with eval smoke tests

## Status
🚧 Month 1 — foundations. Monthly tags `v0.1.0` → `v1.0.0`.

## Author
Sumit Gupta — [GitHub](https://github.com/sumitgupta4242) ·
[LinkedIn](https://linkedin.com/in/sumit-gupta-877666253)
