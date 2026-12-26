# apps/web — Next.js frontend

Owns: chat UI, conversation list, memory inspector, document upload UI,
approval prompts. Talks to `apps/api` over `/api/v1` + SSE only; no direct
DB or model access from the browser.

Status: Day 6 — Next.js + strict TypeScript + Tailwind + ESLint/Prettier +
Vitest, placeholder landing page and chat shell. The shell is local-only:
no API, model or memory is connected until the Month-1 API/SSE days land,
and the UI says so instead of pretending to be a working agent.

## Commands

```bash
pnpm install
pnpm dev          # local dev server
pnpm lint         # ESLint (Next core-web-vitals)
pnpm typecheck    # tsc --noEmit, strict + noUncheckedIndexedAccess
pnpm test         # Vitest (unit + component)
pnpm build        # production build
pnpm format:check # Prettier
```

Versions are pinned exactly in `package.json` with `pnpm-lock.yaml`
committed, same reproducibility rule as the Python toolchain (Day 4).
