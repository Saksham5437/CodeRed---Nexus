from app.graph.models import ABSTRACTION_LEVEL_TYPES, EntityType, RelationshipType
from app.graph.schemas import TraversalDirection


def resolve_entity_types(
    *,
    entity_types: list[EntityType] | None = None,
    abstraction_level: int | None = None,
) -> list[str] | None:
    """Resolve effective entity type list from explicit filter and abstraction level."""
    explicit = [et.value for et in entity_types] if entity_types else None
    level_types = (
        [et.value for et in ABSTRACTION_LEVEL_TYPES[abstraction_level]]
        if abstraction_level is not None and abstraction_level in ABSTRACTION_LEVEL_TYPES
        else None
    )

    if explicit and level_types:
        intersection = [et for et in explicit if et in level_types]
        return intersection
    return explicit or level_types


def resolve_relationship_types(
    relationship_types: list[RelationshipType] | None,
) -> list[str] | None:
    if not relationship_types:
        return None
    return [rt.value for rt in relationship_types]


def normalize_direction(direction: TraversalDirection) -> TraversalDirection:
    return direction


def clamp_limit(limit: int, *, maximum: int = 250) -> int:
    return max(1, min(limit, maximum))


def clamp_depth(depth: int, *, maximum: int = 5) -> int:
    return max(1, min(depth, maximum))
