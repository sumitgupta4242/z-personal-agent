-- Runs once when the Postgres data volume is first initialised
-- (mounted into /docker-entrypoint-initdb.d/ by docker-compose.yml).
--
-- pgvector is the retrieval store (ADR-0003: Postgres + pgvector,
-- not a separate vector database). Creating the extension here —
-- before Day 13 adds SQLAlchemy/Alembic — means the first migration
-- can declare vector columns without a bootstrap step. Migrations
-- still own every table; this file only enables the extension.
CREATE EXTENSION IF NOT EXISTS vector;
