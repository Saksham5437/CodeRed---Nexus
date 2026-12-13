# Advanced Impact Analysis

Impact analysis is a hypothetical, read-only workflow mounted at `/app/impact-analysis`.

The backend takes a workspace-scoped Neo4j snapshot, applies the existing graph semantic rules (`CALLS`, `READS_FROM`, `WRITES_TO`, `CONTAINS`, and related types), and performs a bounded breadth-first traversal with a maximum depth of five and a result limit of 500 entities. Direct, indirect, and transitive classifications are derived from the discovered path depth; the report includes the exact relationship sequence used as evidence.

Risk is a transparent rule-based assessment of propagation depth, affected component count, application involvement, and available criticality metadata. Missing criticality is reported as incomplete rather than converted into a fabricated business score.

`POST /api/v1/impact/analyze` persists the request and structured report in MySQL. The other impact endpoints are workspace- and owner-scoped. No impact endpoint writes to Neo4j. The frontend reuses the Phase 05 Cytoscape canvas and presents target selection, scenario configuration, blast-radius views, paths, risk evidence, and affected components.

The current limitation is that the AI explanation layer is not yet attached to the report; the structured report is the handoff contract for that integration. Historical graph comparison remains out of scope for this phase.
