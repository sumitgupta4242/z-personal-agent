# V1 Audit Checklist (pre-Day-1 preparation, 20 Dec 2026)

Day 1 (Mon 21 Dec 2026) audits [Z AI-Agent](https://github.com/sumitgupta4242/Z-ai-agent),
the v1 prototype, before anything is ported into this repo. This checklist is
the preparation for that audit — it records what to check and the acceptance
bar, not audit findings. Findings land in `docs/migration-from-v1.md` on Day 1.

## Why audit before porting

V1 proved the idea (LangChain/RAG over Google Workspace + Telegram), but v2
has different boundaries: a bounded state-machine runtime, typed tools with
approval gates, tiered memory separate from document RAG, and measured
evaluation. Porting code without an audit would import v1's assumptions —
and possibly its risks — into the production design.

## Scope of the Day-1 audit

### 1. Secrets and history
- [ ] Run a secret scan (Gitleaks) over the full v1 history, not just HEAD.
      V1 history already contains a commit removing sensitive OAuth
      credentials, so history — not the working tree — is the risk surface.
- [ ] Record: scan tool + version, commits scanned, findings by type
      (never the secret values themselves).
- [ ] Decide per finding: rotate/revoke, rewrite history, or accept with a
      written reason. Nothing from v1 history is copied into v2 regardless.
- [ ] Confirm v1 `.gitignore` covers credential JSON, `.env`, and token
      stores; note gaps as v2 `.gitignore` requirements (Day 3 scaffold).

### 2. Dependencies and licences
- [ ] Inventory direct dependencies with pinned/unpinned status and licence.
- [ ] Flag anything unmaintained, copyleft-incompatible with a public repo,
      or duplicated by a v2 choice (e.g. ChromaDB vs PostgreSQL/pgvector).
- [ ] Record the Python version and runtime assumptions v1 actually uses.

### 3. Keep / discard inventory
For each v1 component, one row: component, what it does, verdict
(keep idea / port code / discard), and why. Expected candidates to judge:
- Google Workspace tool knowledge (Gmail/Calendar/Drive behaviours and
  edge cases) — likely keep as specs/tests, not code.
- Prompts — judge individually; v2 prompts are versioned from Day 12.
- Token-optimisation lessons — keep as design notes for the context builder.
- LangChain orchestration — expected discard as core (custom bounded state
  machine instead); record the reasoning, not just the verdict.
- ChromaDB as primary store — expected discard; benchmark in an ADR later.
- Telegram-first UX — expected discard as primary; web first, Telegram as a
  later client.
- Auth handling — judge against v2 OAuth + rotating-session design; any
  credential-file pattern is an automatic discard.

### 4. Behaviour worth preserving
- [ ] List user-visible behaviours v2 must not regress (with examples),
      as seeds for the golden-task eval set (30 tasks by Day 30).
- [ ] Note known v1 failure modes; each becomes a regression-task candidate.

## Acceptance for Day 1

- `docs/migration-from-v1.md` exists with: secret-scan result, dependency/
  licence inventory, keep/discard table with reasons, and the migration
  rationale.
- No secret values, credential files, or v1 history copied into this repo.
- Open questions for Sumit listed explicitly rather than guessed.
