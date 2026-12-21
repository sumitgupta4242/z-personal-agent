# Migration from v1 — Day-1 audit (21 Dec 2026)

Audit of [Z AI-Agent](https://github.com/sumitgupta4242/Z-ai-agent) (v1)
against `docs/v1-audit-checklist.md`, before anything is ported into
z-personal-agent (v2). Method: GitHub connector review of the full commit
history (3 commits) and the HEAD tree/file contents. A local clone for a
Gitleaks run did not complete in this environment, so the secret finding
below is from commit-history inspection, not a scanner verdict — running
Gitleaks over full history remains an open follow-up (Day 4 adds it to
pre-commit/CI for v2; v1 should get the same scan before any history
decision).

## What v1 actually is

A local-first Google Workspace controller: Streamlit UI (`ui/app.py`),
a local Ollama model (`llama3` default, `ollama_agent.py`), and 28 tools
across Gmail (6), Calendar (4), Drive (6), Sheets (5), Docs (4) and
People/Contacts (3) registered in `tool_registry.py`. Docker +
docker-compose run Streamlit and Ollama together.

Correction to earlier descriptions (including this repo's README, fixed
in the same commit): v1 does **not** use LangChain, ChromaDB, RAG or
Telegram. There is no retrieval, no persistent memory beyond the
in-process chat history list, and no evaluation harness. That gap list
is exactly the v2 scope.

## Secrets and history — action needed

- History is 3 commits: initial commit (7 May 2026), then
  "Remove sensitive OAuth credentials", then an auth fix. Removing a
  file in a later commit does **not** remove it from history: whatever
  OAuth credential material was in the initial commit is still
  retrievable from the public repo's history.
- No secret values are recorded here, and nothing from v1 history is
  copied into v2.
- Decision for Sumit (not guessed): (1) rotate/revoke the Google OAuth
  client secret that was committed, if not already done; (2) decide
  whether to rewrite v1 history or accept it with the secret rotated.
  Rotation is the non-negotiable part; history rewrite is optional
  once the secret is dead.
- HEAD `.gitignore` covers only `token.json` and `client_secret.json`.
  Gaps that become v2 requirements (Day 3 scaffold / Day 4 tooling):
  `.env*`, `credentials/`, `__pycache__/`, `*.pyc`, token stores.
  Evidence: `__pycache__/*.pyc` files are committed in v1 HEAD.

## Dependencies and licences

`requirements.txt` — 6 direct dependencies, all lower-bounded only
(`>=`), none pinned, no lockfile:

| Dependency | Floor | Licence (upstream) | v2 verdict |
|---|---|---|---|
| streamlit | >=1.35.0 | Apache-2.0 | Discard (Next.js web UI) |
| google-auth | >=2.29.0 | Apache-2.0 | Keep idea; server-side OAuth design differs |
| google-auth-oauthlib | >=1.2.0 | Apache-2.0 | Discard desktop-flow pattern |
| google-auth-httplib2 | >=0.2.0 | Apache-2.0 | Discard with above |
| google-api-python-client | >=2.130.0 | Apache-2.0 | Keep for Google tools (Weeks 12–13) |
| requests | >=2.31.0 | Apache-2.0 | Replace with typed async HTTP client |

No copyleft conflicts. Runtime assumptions: Python 3.11 in the
Dockerfile (README says 3.11+), yet committed bytecode is CPython 3.14 —
local and Docker environments had already drifted. No `LICENSE` file in
v1; v2 should add one explicitly. No tests anywhere in v1.

## Keep / discard

| Component | Verdict | Why |
|---|---|---|
| 28 Google tool definitions (names, params, API quirks) | Keep as specs/tests | Hard-won knowledge of Gmail/Calendar/Drive/Sheets/Docs/People APIs; port as typed tool manifests + golden tasks, not code |
| System-prompt date anchoring ("calculate exact dates, never guess") | Keep idea | Good instinct; v2 makes it a versioned prompt + deterministic date tools |
| One-tool-call-at-a-time JSON protocol | Discard | Regex-parsed JSON in markdown fences is fragile; v2 uses structured outputs + a bounded state machine with step/time/cost limits |
| Write tools with no approval (`gmail_send`, `calendar_delete`, `drive_make_public`, `drive_delete`) | Discard — the core v2 fix | The LLM could send mail, delete events/files and make files public with no human gate; v2 policy engine + approval preview lands before any write tool (Day 28) |
| Desktop OAuth + uploaded `client_secret.json` / `token.json` files | Discard | Credential-file pattern caused the history incident; v2: web OAuth, encrypted token storage, incremental scopes |
| Streamlit UI | Discard | Fine for a prototype; v2 needs streaming chat, approval dialogs, memory inspector — Next.js |
| Ollama local model | Keep as a provider option | Local-first is a real feature; v2 keeps it behind the provider interface (Day 96) with hosted models for quality |
| Docker/compose setup | Keep idea | Healthcheck + volume pattern carries over; v2 images are multi-stage, non-root (Days 8–9) |
| In-process history list as "memory" | Discard | Unbounded, unpersisted, no provenance; v2 tiered memory is a headline feature |

## Behaviours to preserve (golden-task seeds)

From the v1 README examples, as seeds for the 30-task golden set (Day 30):
next-5-meetings listing; unread-mail search by sender + relative date;
calendar event creation with timezone; Drive search + share; Doc
creation with content; Sheets append-row. Each becomes a fixture with
allowed/forbidden actions — in v2, the share/send/delete variants must
stop at an approval gate, which v1 never did.

## Open questions for Sumit

1. Was the committed Google OAuth secret rotated/revoked after removal?
2. Rewrite v1 history, or accept it once the secret is dead?
3. Add a LICENSE to v1 (and pick v2's licence) — MIT or Apache-2.0?
