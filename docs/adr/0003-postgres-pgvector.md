# ADR-0003: PostgreSQL + pgvector as the system of record

- **Status:** Accepted
- **Date:** 2026-12-25 (Day 5; chosen in the 180-day plan,
  2026-12-19, recorded here)

## Context

V2 stores several kinds of data with different rules:

- **Relational state:** users, identities, sessions, conversations,
  messages, agent runs and run events, approvals.
- **Tiered memory:** preferences and facts with provenance, editable
  and deletable by the user.
- **Retrieval corpus:** document chunks and their embeddings, queried
  with ACL filtering by user before ranking, and measured separately
  from generation quality.
- **Operational data:** token/cost/latency per run, eval results.

The hard requirements are user isolation, deletion that actually
deletes (rows *and* embeddings *and* derived memory), transactional
consistency between a run and its events/approvals, migrations clean
from an empty database, and backups with a tested restore. Vector
search must support metadata/ACL filtering inside the same query, not
as a post-filter that can leak or starve results.

## Decision

PostgreSQL with the pgvector extension is the single system of record
for all of the above. Embeddings live in pgvector columns next to the
rows they describe, with the embedding model/version recorded per row
so a model change is a backfill, not a silent corruption. Redis holds
only the arq queue, rate limits, and short-lived cache — never the
only copy of anything.

## Alternatives considered

- **ChromaDB (or another standalone vector store) + Postgres for the
  rest.** Rejected: two systems of record means two backup/restore
  stories, two deletion paths, and no transaction spanning "delete the
  document" and "delete its embeddings". ACL filtering becomes
  application-level post-filtering across systems, which is exactly
  where cross-user leakage bugs live. Chroma is a fine prototype tool;
  v2's bar is production-shaped.
- **SQLite + a vector extension.** Rejected: excellent for local-first
  single-user tools, but concurrent API + worker writes, row-level
  isolation testing, and the deployment/backup story are all weaker
  for a hosted multi-user shape.
- **Managed vector database (Pinecone etc.).** Rejected: another
  vendor, another bill against a ~US$10/month budget, and personal
  memory/document embeddings leaving the primary database for no
  capability pgvector lacks at this scale.
- **Elasticsearch/OpenSearch for hybrid search.** Deferred, not
  rejected forever: Postgres full-text search + pgvector covers hybrid
  retrieval in Month 1–2; revisit only if measured retrieval quality
  demands it.

## Consequences

- One backup, one restore drill, one deletion path — the privacy
  story is auditable end to end.
- ACL-filtered retrieval is a single SQL query: `WHERE user_id = …`
  before vector ranking, testable with isolation tests.
- Migrations (Alembic, Day 13) cover schema and vector columns
  together; a fresh clone reaches a working database from empty.
- Known limits: pgvector index tuning (HNSW parameters, recall vs
  latency) becomes our job as the corpus grows, and very large-scale
  ANN is not its strength. At personal-agent scale that trade is
  correct; the embedding-version column keeps a future migration
  possible without data loss.
