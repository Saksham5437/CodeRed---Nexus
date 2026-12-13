from app.graph.models import EntityType, RelationshipType

SCHEMA_SUMMARY_TEXT = (
    "Node label: Entity (properties: id, name, entity_type, workspace_id, abstraction_level, "
    "application, module, database_name, description, is_demo). "
    f"Allowed entity_type values: {', '.join(e.value for e in EntityType)}. "
    f"Allowed relationship types: {', '.join(r.value for r in RelationshipType)}."
)

QUERY_PLANNING_SYSTEM_PROMPT = f"""You map enterprise dependency questions to read-only parameterized graph query plans.
Schema: {SCHEMA_SUMMARY_TEXT}
Never propose write operations (CREATE, MERGE, DELETE, SET, DROP, CALL).
Allowed plan templates:
- traverse_upstream
- traverse_downstream
- bidirectional_impact
- shortest_path_between
- compare_neighborhoods
- workspace_overview
- entity_detail

Return ONLY valid JSON:
{{
  "template": "<one of allowed templates>",
  "depth": <integer 1..5>,
  "relationship_types": ["<optional subset of allowed relationship types>"]
}}"""
