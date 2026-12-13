# Known Issues & Fixes

## Bugs Discovered & Fixed During QA
1. **`BUG-01` (HIGH — FIXED)**: In `backend/app/api/v1/endpoints/admin.py` (`update_user_status`), `user_id` was already typed as `uuid.UUID`, and calling `uuid.UUID(user_id)` raised `TypeError: int() argument must be a string, a bytes-like object or a real number, not 'UUID'` on `PATCH /api/v1/admin/users/{user_id}/status`. Fixed to pass `user_id` directly and re-verified (`200 OK` live).

## Open Medium / Low Findings & External Blockers
1. **External Blocker — Live LLM Provider (`LLM_API_KEY` unset)**: `LLM_PROVIDER` and `LLM_API_KEY` are currently empty in `backend/.env`. Live `POST /api/v1/assistant/query` honestly returns `503 CONFIGURATION_ERROR` (`"AI LLM provider is not configured..."`) rather than fabricating AI answers. All AI pipeline stages, Cypher safety rules, and MySQL persistence are verified via automated controlled fixtures (`test_ai_pipeline.py`, `test_assistant_api.py`).
2. **Medium — Workspace `graph_status` Sync After Ingestion Publish**: Observed in live UI (`03_explorer_retail.png`): after `IngestionService.approve()` publishes nodes and relationships to Neo4j, the MySQL `workspaces.graph_status` column remains `"disconnected"` in the sidebar badge even though Explorer loads all `19` entities / `19` relationships cleanly from Neo4j.
3. **Low — Initial Cytoscape `fcose` Placement on Disconnected Subgraphs**: Observed in `03_explorer_retail.png`: when `randomize: false` is passed on initial L2 load of disconnected components, `fcose` clusters nodes along a tight diagonal near the lower edge until re-centered or switched to Hierarchical (`dagre`) / Circular (`circle`).
4. **Low — Source Code Parsers**: `app/ingestion/adapters.py` supports `CSV`, `JSON`, and `SQL DDL` (`sql`/`ddl`); programming language AST parsers (Python/Java/COBOL) are not implemented and `.py` uploads are cleanly rejected (`400 Bad Request`).
