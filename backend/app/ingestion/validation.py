from collections import Counter

from app.graph.models import EntityType, RelationshipType
from app.ingestion.adapters import ParsedSource


def validate_source(parsed: ParsedSource, existing_ids: set[str]) -> tuple[list[dict], list[dict]]:
    valid_entities: list[dict] = []
    seen_entities: set[str] = set()
    for item in parsed.entities:
        errors: list[str] = []
        if item.id in seen_entities:
            errors.append("Duplicate entity identifier in source")
        if item.entity_type not in {value.value for value in EntityType}:
            errors.append("Unsupported entity type")
        seen_entities.add(item.id)
        valid_entities.append({"id": item.id, "entity_type": item.entity_type, "name": item.name, "description": item.description, "metadata": item.metadata, "status": "duplicate" if item.id in existing_ids else ("error" if errors else "valid"), "errors": errors})
    known_ids = existing_ids | {item["id"] for item in valid_entities}
    valid_relationships: list[dict] = []
    seen_relationships: set[str] = set()
    for item in parsed.relationships:
        errors: list[str] = []
        if item.id in seen_relationships:
            errors.append("Duplicate relationship identifier in source")
        if item.source_id not in known_ids or item.target_id not in known_ids:
            errors.append("Relationship endpoint is unresolved")
        if item.relationship_type not in {value.value for value in RelationshipType}:
            errors.append("Unsupported relationship type")
        seen_relationships.add(item.id)
        valid_relationships.append({"id": item.id, "source_id": item.source_id, "target_id": item.target_id, "relationship_type": item.relationship_type, "metadata": item.metadata, "status": "error" if errors else "valid", "errors": errors})
    return valid_entities, valid_relationships

