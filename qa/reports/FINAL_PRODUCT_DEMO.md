# Final Product Demonstration — Code Red 2026 (Nexus Platform)

## 1. End-to-End Walkthrough (Verified Live)
1. **Public Portal & Registration**: Visit `http://127.0.0.1:5174/` -> **Get Started** -> `/register` creates a `user`-role account hashed with Argon2id in MySQL (`codered_db`) and dispatches a CodeRed-branded verification email via Gmail SMTP (`smtp.gmail.com:587`).
2. **Verification & Sign In**: Clicking `VERIFY EMAIL ADDRESS` activates the account at `/verify-email` and enables `/login` -> redirects to `/app` Dashboard.
3. **Workspace & Multi-Format Ingestion (`/app/ingestion`)**: Create a workspace, upload `JSON`, `SQL DDL`, or `CSV` architecture files (`project1_retail_commerce.json`, `project1_retail_schema.sql`, `project1_retail_links.csv`), monitor background parsing/validation, review duplicates/errors, and click **Approve & Publish** to commit nodes & edges to Neo4j.
4. **Knowledge Graph Explorer (`/app/explorer`)**: Search entities (`ORDER_PROCESSING`), switch abstraction levels (`L1..L5`), switch layouts (`Force-Directed`, `Hierarchical`, `Circular`, `Grid`), inspect metadata, expand neighbors without duplicates, and trace semantic upstream/downstream dependencies.
5. **Impact & Blast-Radius Analysis (`/app/impact-analysis`)**: Select any Neo4j entity (e.g., `INVENTORY_ALLOCATION_SERVICE`), pick a hypothetical scenario (`MODIFY_SERVICE`, `MODIFY_FIELD`, etc.), run read-only blast-radius traversal (`22` affected components across `6` direct, `10` indirect, `6` transitive in `63.91ms`), inspect paths, and review rule-based risk factors.
6. **AI Assistant (`/app/assistant`)**: View graph-derived workspace suggestions pulled live from Neo4j (`/assistant/suggestions` returned `6` Retail Commerce questions); configure `LLM_PROVIDER` + `LLM_API_KEY` in `backend/.env` to enable live LLM synthesis grounded in Neo4j evidence.

## 2. Live Browser Evidence (Captured Screenshots)
All screenshots were captured in headless Chrome against the live `127.0.0.1:5174` + `127.0.0.1:8001` + MySQL + Neo4j stack with `0` console errors, `0` page errors, and `0` horizontal overflow:
- `qa/screenshots/01_landing.png` — Public Portal Hero
- `qa/screenshots/02_dashboard.png` — Authenticated Dashboard (`User B`)
- `qa/screenshots/03_explorer_retail.png` — Live Cytoscape Explorer rendering ingested Neo4j entities
- `qa/screenshots/04_ingestion.png` — Enterprise Ingestion Workspace
- `qa/screenshots/05_impact_analysis.png` — Impact & Blast-Radius Workspace
- `qa/screenshots/06_assistant.png` — AI Knowledge Assistant Workspace
- `qa/screenshots/07_mobile_explorer.png` — Mobile (`390×844`) responsive Explorer (`mobileOverflow: false`)
