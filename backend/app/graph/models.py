from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EntityType(str, Enum):
    APPLICATION = "APPLICATION"
    MODULE = "MODULE"
    PROGRAM = "PROGRAM"
    FUNCTION = "FUNCTION"
    DATABASE = "DATABASE"
    TABLE = "TABLE"
    FIELD = "FIELD"
    BUSINESS_RULE = "BUSINESS_RULE"
    API = "API"
    SERVICE = "SERVICE"
    REPORT = "REPORT"


class RelationshipType(str, Enum):
    CONTAINS = "CONTAINS"
    CALLS = "CALLS"
    READS_FROM = "READS_FROM"
    WRITES_TO = "WRITES_TO"
    DEPENDS_ON = "DEPENDS_ON"
    IMPLEMENTS = "IMPLEMENTS"
    USES = "USES"
    REFERENCES = "REFERENCES"
    EXPOSES = "EXPOSES"
    TRIGGERS = "TRIGGERS"
    DERIVES_FROM = "DERIVES_FROM"


ABSTRACTION_LEVEL_TYPES: dict[int, tuple[EntityType, ...]] = {
    1: (EntityType.APPLICATION, EntityType.DATABASE, EntityType.SERVICE),
    2: (
        EntityType.APPLICATION,
        EntityType.MODULE,
        EntityType.SERVICE,
        EntityType.API,
        EntityType.DATABASE,
        EntityType.REPORT,
    ),
    3: (
        EntityType.MODULE,
        EntityType.PROGRAM,
        EntityType.SERVICE,
        EntityType.BUSINESS_RULE,
        EntityType.API,
    ),
    4: (
        EntityType.PROGRAM,
        EntityType.FUNCTION,
        EntityType.API,
        EntityType.BUSINESS_RULE,
        EntityType.REPORT,
    ),
    5: (
        EntityType.DATABASE,
        EntityType.TABLE,
        EntityType.FIELD,
        EntityType.PROGRAM,
        EntityType.BUSINESS_RULE,
    ),
}

ABSTRACTION_LEVEL_LABELS: dict[int, str] = {
    1: "Enterprise Architecture",
    2: "Applications & Systems",
    3: "Modules & Programs",
    4: "Functions & APIs",
    5: "Databases, Tables & Fields",
}


@dataclass(frozen=True)
class GraphNode:
    id: str
    name: str
    entity_type: EntityType
    workspace_id: str
    abstraction_level: int = 3
    description: str = ""
    application: str | None = None
    module: str | None = None
    database_name: str | None = None
    source: str | None = None
    is_demo: bool = False
    created_at: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class GraphEdge:
    id: str
    source_id: str
    target_id: str
    relationship_type: RelationshipType
    workspace_id: str
    description: str = ""
    is_demo: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)
