# workers/worker — arq background worker

Owns: async jobs — memory extraction pipeline, document ingestion
(parse -> chunk -> embed -> pgvector), scheduled/reminder work.
Jobs must be idempotent and resumable; a kill-and-retry must not
duplicate side effects.

Status: scaffold only (Day 3). First real job: memory extraction, Day 33.
