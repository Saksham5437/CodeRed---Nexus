from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.graph.schemas import GraphEdgeOut, GraphNodeOut

ChangeType = Literal[
    "MODIFY_FIELD",
    "MODIFY_TABLE_STRUCTURE",
    "CHANGE_API_CONTRACT",
    "MODIFY_BUSINESS_RULE",
    "MODIFY_PROGRAM",
    "MODIFY_SERVICE",
    "DEPRECATE_COMPONENT",
    "REMOVE_COMPONENT",
]
ImpactClassification = Literal[
    "DIRECT",
    "INDIRECT",
    "TRANSITIVE",
    "POTENTIAL",
    "UNKNOWN",
]
AnalysisView = Literal["all", "direct", "indirect", "upstream", "downstream"]


class ImpactAnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)
    entity_id: str = Field(min_length=1, max_length=128)
    change_type: ChangeType
    change_description: str = Field(default="", max_length=2000)
    depth: int = Field(default=3, ge=1, le=5)
    direction: Literal["all", "upstream", "downstream"] = "all"
    relationship_types: list[str] | None = Field(default=None, max_length=12)
    entity_types: list[str] | None = Field(default=None, max_length=12)


class ImpactPath(BaseModel):
    source_id: str
    target_id: str
    node_ids: list[str]
    relationship_types: list[str]
    length: int
    evidence: list[str]


class AffectedComponent(BaseModel):
    node: GraphNodeOut
    classification: ImpactClassification
    depth: int
    relationship_path: list[str]
    relationship_types: list[str]
    criticality: str | None = None
    evidence_status: Literal["confirmed", "inferred", "insufficient"]
    evidence: list[str]


class RiskAssessment(BaseModel):
    status: Literal["complete", "incomplete"]
    category: Literal["LOW", "MEDIUM", "HIGH", "UNDETERMINED"]
    factors: list[str]
    evidence: list[str]
    missing_information: list[str]
    recommended_actions: list[str]


class ImpactSummary(BaseModel):
    total_affected: int
    direct: int
    indirect: int
    transitive: int
    applications_involved: int
    paths_discovered: int
    risk_status: str


class ImpactAnalysisResponse(BaseModel):
    id: str | None = None
    workspace_id: str
    entity: GraphNodeOut
    change_type: ChangeType
    change_description: str
    depth: int
    direction: str
    summary: ImpactSummary
    nodes: list[GraphNodeOut]
    edges: list[GraphEdgeOut]
    affected_components: list[AffectedComponent]
    paths: list[ImpactPath]
    risk: RiskAssessment
    recommendations: list[str]
    generated_at: datetime | None = None


class ImpactAnalysisSummary(BaseModel):
    id: str
    workspace_id: str
    name: str
    entity_name: str
    change_type: ChangeType
    created_at: datetime
    summary: ImpactSummary


class ImpactAnalysisListResponse(BaseModel):
    workspace_id: str
    items: list[ImpactAnalysisSummary]
    total: int
    offset: int
    limit: int


class EntityPreviewResponse(BaseModel):
    workspace_id: str
    entity: GraphNodeOut
    direct_relationship_count: int
    incoming_relationships: list[GraphEdgeOut]
    outgoing_relationships: list[GraphEdgeOut]
    connected_nodes: list[GraphNodeOut]


class ImpactPathResponse(BaseModel):
    analysis_id: str
    paths: list[ImpactPath]

