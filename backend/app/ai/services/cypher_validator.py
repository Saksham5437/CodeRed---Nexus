import re
from dataclasses import dataclass

from app.graph.models import EntityType, RelationshipType

FORBIDDEN_CYPHER_PATTERN = re.compile(
    r"\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|ALTER|GRANT|REVOKE|DENY|FOREACH|LOAD\s+CSV|CALL\s+DBMS|CALL\s+APOC|START|USING\s+PERIODIC)\b",
    re.IGNORECASE,
)

ENTITY_ID_PATTERN = re.compile(r"^[A-Za-z0-9_:\-\.]{1,128}$")
ALLOWED_NODE_LABELS: frozenset[str] = frozenset({"Entity", *(e.value for e in EntityType)})
ALLOWED_REL_TYPES: frozenset[str] = frozenset(r.value for r in RelationshipType)

VALIDATED_QUERY_TEMPLATES: dict[str, str] = {
    "traverse_upstream": (
        "MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id}) "
        "WITH n MATCH p=(n)-[r*1..$depth]-(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
    "traverse_downstream": (
        "MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id}) "
        "WITH n MATCH p=(n)-[r*1..$depth]-(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
    "bidirectional_impact": (
        "MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id}) "
        "WITH n MATCH p=(n)-[r*1..$depth]-(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
    "shortest_path_between": (
        "MATCH (a:Entity {workspace_id: $workspace_id, id: $source_id}), "
        "(b:Entity {workspace_id: $workspace_id, id: $target_id}) "
        "MATCH p=shortestPath((a)-[*1..$depth]-(b)) "
        "RETURN p LIMIT $limit"
    ),
    "compare_neighborhoods": (
        "MATCH (n:Entity {workspace_id: $workspace_id}) WHERE n.id IN $node_ids "
        "OPTIONAL MATCH (n)-[r]-(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
    "workspace_overview": (
        "MATCH (n:Entity {workspace_id: $workspace_id}) "
        "OPTIONAL MATCH (n)-[r]->(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
    "entity_detail": (
        "MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id}) "
        "OPTIONAL MATCH (n)-[r]-(m:Entity {workspace_id: $workspace_id}) "
        "RETURN n, r, m LIMIT $limit"
    ),
}


class CypherValidationError(ValueError):
    """Raised when a proposed Cypher statement or query parameter violates read-only policy."""


@dataclass(frozen=True)
class ValidatedQueryPlan:
    template_name: str
    cypher_audit: str
    workspace_id: str
    depth: int
    limit: int
    relationship_types: list[str] | None = None


class CypherValidator:
    """Strict allowlist and static-safety validator for natural-language graph queries."""

    @staticmethod
    def validate_entity_id(entity_id: str) -> str:
        cleaned = entity_id.strip()
        if not ENTITY_ID_PATTERN.match(cleaned):
            raise CypherValidationError(f"Invalid entity identifier format: '{entity_id}'.")
        return cleaned

    @staticmethod
    def validate_relationship_types(rel_types: list[str] | None) -> list[str] | None:
        if not rel_types:
            return None
        validated: list[str] = []
        for raw in rel_types:
            upper = raw.strip().upper()
            if upper not in ALLOWED_REL_TYPES:
                raise CypherValidationError(f"Disallowed relationship type: '{raw}'.")
            if upper not in validated:
                validated.append(upper)
        return validated

    @staticmethod
    def validate_cypher_text(cypher: str) -> str:
        stripped = cypher.strip()
        if not stripped:
            raise CypherValidationError("Empty Cypher query is not permitted.")
        if ";" in stripped:
            raise CypherValidationError("Chained Cypher statements (';') are rejected.")
        if FORBIDDEN_CYPHER_PATTERN.search(stripped):
            raise CypherValidationError("Mutating or administrative Cypher clauses are rejected.")
        if not re.match(r"^(MATCH|OPTIONAL\s+MATCH|WITH)\b", stripped, re.IGNORECASE):
            raise CypherValidationError("Only read-only MATCH queries are permitted.")
        if "$workspace_id" not in stripped:
            raise CypherValidationError("Query must enforce parameterized $workspace_id scoping.")

        # Validate any explicit node labels in pattern like (n:Label)
        for label_match in re.finditer(r":([A-Za-z_][A-Za-z0-9_]*)", stripped):
            token = label_match.group(1)
            # Determine if this token appears inside square brackets [:REL] vs node (:Label)
            before = stripped[: label_match.start()]
            last_open_paren = before.rfind("(")
            last_open_bracket = before.rfind("[")
            if last_open_bracket > last_open_paren:
                if token not in ALLOWED_REL_TYPES:
                    raise CypherValidationError(f"Disallowed relationship label ':{token}'.")
            else:
                if token not in ALLOWED_NODE_LABELS:
                    raise CypherValidationError(f"Disallowed node label ':{token}'.")

        return stripped

    def validate_plan(
        self,
        *,
        template_name: str,
        workspace_id: str,
        depth: int,
        limit: int = 80,
        entity_ids: list[str] | None = None,
        relationship_types: list[str] | None = None,
    ) -> ValidatedQueryPlan:
        template = VALIDATED_QUERY_TEMPLATES.get(template_name)
        if template is None:
            raise CypherValidationError(f"Unknown query template '{template_name}'.")
        self.validate_cypher_text(template)

        if entity_ids:
            for eid in entity_ids:
                self.validate_entity_id(eid)

        safe_depth = max(1, min(5, int(depth)))
        safe_limit = max(1, min(150, int(limit)))
        safe_rels = self.validate_relationship_types(relationship_types)

        return ValidatedQueryPlan(
            template_name=template_name,
            cypher_audit=f"TEMPLATE[{template_name}] · READ-ONLY · depth<= {safe_depth} · limit<= {safe_limit}",
            workspace_id=workspace_id,
            depth=safe_depth,
            limit=safe_limit,
            relationship_types=safe_rels,
        )
