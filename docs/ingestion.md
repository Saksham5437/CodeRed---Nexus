# Enterprise data ingestion

Phase 08 adds workspace-scoped, approval-gated graph ingestion at `/app/ingestion` and `/api/v1/ingestion`.

## Supported formats

- CSV: entity rows use `id` or catalog-export `entity_id`, plus `entity_type,name,description`; relationship rows use `id,source_id,target_id,relationship_type`.
- JSON: an object containing `entities` and `relationships` arrays; entity records accept either `id` or catalog-export `entity_id`.
- SQL DDL: `CREATE TABLE` definitions with columns and `FOREIGN KEY ... REFERENCES` clauses. DDL is parsed only; it is never executed.

Uploaded files are limited to 10 MB and are processed in a FastAPI background task. The bounded upload bytes are not executed or exposed as a filesystem path. Redis records short-lived stage/progress information when configured; MySQL remains the source of truth for job state, candidates, validation errors, approvals, and published versions.

The pipeline is parse → normalize → validate → review → publish. Candidate entities and relationships are stored in the ingestion job staging record. Approval is required before the Neo4j upsert. Publishing uses workspace-scoped `Entity`/`RELATES_TO` MERGE keys (`workspace_id:id`) and writes source/version provenance. Existing Explorer, Assistant, and Impact Analysis features continue querying the same Neo4j graph.

Run Alembic migration `20261213_0005` after `20261213_0004`. Source-code ingestion and durable external worker queues are not claimed in this phase; the current background execution is process-local and should be moved to a durable worker when deployment infrastructure is introduced.
