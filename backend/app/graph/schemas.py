from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.graph.models import EntityType, RelationshipType

TraversalDirection = Literal["all", "upstream", "downstream"]


class GraphNodeOut(BaseModel):
    id: str
    name: str
    entity_type: EntityType
    workspace_id: str
    abstraction_level: int
    description: str = ""
    application: str | None = None
    module: str | None = None
    database_name: str | None = None
    source: str | None = None
    is_demo: bool = False
    created_at: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphEdgeOut(BaseModel):
    id: str
    source: str
    target: str
    relationship_type: RelationshipType
    workspace_id: str
    direction: Literal["directed"] = "directed"
    description: str = ""
    is_demo: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphOverviewResponse(BaseModel):
    workspace_id: str
    abstraction_level: int
    level_label: str
    is_demo_dataset: bool
    nodes: list[GraphNodeOut]
    edges: list[GraphEdgeOut]
    total_nodes: int
    total_edges: int


class GraphNodeListResponse(BaseModel):
    workspace_id: str
    items: list[GraphNodeOut]
    total: int
    offset: int
    limit: int


class GraphNodeDetailResponse(BaseModel):
    node: GraphNodeOut
    incoming_relationships: list[GraphEdgeOut]
    outgoing_relationships: list[GraphEdgeOut]
    connected_nodes: list[GraphNodeOut]
    connected_count: int


class GraphTraversalResponse(BaseModel):
    workspace_id: str
    root_node_id: str
    direction: TraversalDirection
    depth: int
    nodes: list[GraphNodeOut]
    edges: list[GraphEdgeOut]


class GraphRelationshipListResponse(BaseModel):
    workspace_id: str
    items: list[GraphEdgeOut]
    total: int
    offset: int
    limit: int


class GraphSearchResponse(BaseModel):
    workspace_id: str
    query: str
    items: list[GraphNodeOut]


class GraphExpandRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)
    node_id: str = Field(min_length=1, max_length=128)
    depth: int = Field(default=1, ge=1, le=3)
    direction: TraversalDirection = "all"
    existing_node_ids: list[str] = Field(default_factory=list, max_length=500)
    entity_types: list[EntityType] | None = None
    relationship_types: list[RelationshipType] | None = None
    limit: int = Field(default=60, ge=1, le=200)


class GraphSubgraphRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)
    root_node_id: str | None = Field(default=None, max_length=128)
    abstraction_level: int | None = Field(default=None, ge=1, le=5)
    entity_types: list[EntityType] | None = None
    relationship_types: list[RelationshipType] | None = None
    application: str | None = Field(default=None, max_length=120)
    module: str | None = Field(default=None, max_length=120)
    database_name: str | None = Field(default=None, max_length=120)
    direction: TraversalDirection = "all"
    depth: int = Field(default=2, ge=1, le=5)
    limit: int = Field(default=100, ge=1, le=250)


class GraphSubgraphResponse(BaseModel):
    workspace_id: str
    nodes: list[GraphNodeOut]
    edges: list[GraphEdgeOut]
    truncated: bool = False


class GraphStatisticsResponse(BaseModel):
    workspace_id: str
    total_nodes: int
    total_relationships: int
    entity_type_counts: dict[str, int]
    relationship_type_counts: dict[str, int]
    applications: list[str]
    modules: list[str]
    databases: list[str]
    is_demo_dataset: bool


class SeedDemoGraphRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)


class SeedDemoGraphResponse(BaseModel):
    workspace_id: str
    nodes_created: int
    relationships_created: int
    is_demo_dataset: bool = True
    message: str
