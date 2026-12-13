import json
from typing import Any

from app.graph.models import EntityType, RelationshipType
from app.graph.schemas import GraphEdgeOut, GraphNodeOut


def _serialize_timestamp(value: Any) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return str(value.isoformat())
    return str(value)


def _serialize_metadata(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def serialize_node(record_node: Any) -> GraphNodeOut:
    """Convert a Neo4j node or dict representation into a validated GraphNodeOut."""
    props = dict(record_node)
    raw_type = str(props.get("entity_type", EntityType.PROGRAM.value))
    try:
        entity_type = EntityType(raw_type)
    except ValueError:
        entity_type = EntityType.PROGRAM

    reserved_keys = {
        "uid",
        "id",
        "name",
        "entity_type",
        "workspace_id",
        "abstraction_level",
        "description",
        "application",
        "module",
        "database_name",
        "source",
        "is_demo",
        "created_at",
        "metadata",
    }
    metadata = {k: v for k, v in props.items() if k not in reserved_keys and v is not None}

    return GraphNodeOut(
        id=str(props["id"]),
        name=str(props.get("name", props["id"])),
        entity_type=entity_type,
        workspace_id=str(props.get("workspace_id", "")),
        abstraction_level=int(props.get("abstraction_level", 3)),
        description=str(props.get("description") or ""),
        application=props.get("application"),
        module=props.get("module"),
        database_name=props.get("database_name"),
        source=props.get("source"),
        is_demo=bool(props.get("is_demo", False)),
        created_at=_serialize_timestamp(props.get("created_at")),
        metadata={**_serialize_metadata(props.get("metadata")), **metadata},
    )


def serialize_edge(
    rel_props: Any,
    *,
    source_id: str,
    target_id: str,
) -> GraphEdgeOut:
    """Convert a Neo4j relationship or dict into a validated GraphEdgeOut."""
    props = dict(rel_props)
    raw_type = str(props.get("relationship_type", RelationshipType.DEPENDS_ON.value))
    try:
        relationship_type = RelationshipType(raw_type)
    except ValueError:
        relationship_type = RelationshipType.DEPENDS_ON

    reserved_keys = {
        "uid",
        "id",
        "workspace_id",
        "relationship_type",
        "description",
        "is_demo",
        "created_at",
        "metadata",
    }
    metadata = {k: v for k, v in props.items() if k not in reserved_keys and v is not None}

    return GraphEdgeOut(
        id=str(props.get("id") or f"{source_id}-{relationship_type.value}-{target_id}"),
        source=source_id,
        target=target_id,
        relationship_type=relationship_type,
        workspace_id=str(props.get("workspace_id", "")),
        direction="directed",
        description=str(props.get("description") or ""),
        is_demo=bool(props.get("is_demo", False)),
        metadata={**_serialize_metadata(props.get("metadata")), **metadata},
    )
