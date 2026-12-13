# QA Test Plan — Code Red 2026 (Nexus Platform)

## 1. Scope & Objectives
Validate the complete **Intelligent Knowledge Graph Visualization (Unisys PS-01)** platform end-to-end against live local infrastructure (`FastAPI`, `React + Vite`, `MySQL 8.x`, `Neo4j`, `Redis`, and `Gmail SMTP`), without mocked responses in live integration runs.

## 2. Test Matrix
| Area | Coverage |
| --- | --- |
| Infrastructure | Health checks (`/api/v1/health`), Alembic head (`20261213_0005`), MySQL/Neo4j/Redis live connectivity, SMTP transport |
| Authentication & RBAC | Registration, duplicate email (`409`), invalid/weak inputs (`422`), Argon2id hashing, login, wrong password (`401`), refresh rotation, admin RBAC (`403` vs `200`), `PATCH /admin/users/{id}/status` |
| Multi-Format Ingestion | `JSON`, `SQL DDL`, `CSV` valid uploads, background parsing/validation, deduplication on re-upload, approval & Neo4j publishing, negative rejection (`.py`, empty, path traversal, malformed JSON, missing CSV columns, unresolved refs) |
| Enterprise Projects | 5 domain projects: Retail Commerce, Banking & Financial, Hospital Management, Logistics & Supply Chain, University Management |
| Explorer & Traversal | Level-filtered overview, entity search, neighbor expansion, semantic upstream/downstream traversal, desktop (`1440×900`) & mobile (`390×844`) rendering |
| Impact Analysis | `MODIFY_SERVICE`, `MODIFY_TABLE_STRUCTURE`, `CHANGE_API_CONTRACT`, depth classification (`DIRECT`/`INDIRECT`/`TRANSITIVE`), risk status (`complete`/`incomplete`), path extraction |
| AI Assistant | `/assistant/health`, Neo4j-derived `/assistant/suggestions`, unconfigured LLM honesty (`503`), plus controlled unit/integration suite (`test_ai_pipeline.py`, `test_assistant_api.py`) |
| Security & Isolation | `401` unauthenticated/malformed JWT, `403` cross-workspace graph/impact/ingestion/admin access, rate limiting (`429`) |
