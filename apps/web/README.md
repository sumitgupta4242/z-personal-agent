# apps/web — Next.js frontend

Owns: chat UI, conversation list, memory inspector, document upload UI,
approval prompts. Talks to `apps/api` over `/api/v1` + SSE only; no direct
DB or model access from the browser.

Status: scaffold only (Day 3). Next.js + strict TypeScript lands Day 6.
