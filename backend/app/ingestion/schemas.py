from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.graph.models import EntityType, RelationshipType

JobStatus = Literal["QUEUED", "PARSING", "VALIDATING", "READY_FOR_REVIEW", "APPROVED", "PUBLISHED", "REJECTED", "FAILED"]


class IngestionEntityCandidateDto(BaseModel):
    id: str
    entity_type: EntityType
    name: str
    description: str = ""
    metadata: dict = Field(default_factory=dict)
    status: Literal["valid", "duplicate", "error"]
    errors: list[str] = Field(default_factory=list)


class IngestionRelationshipCandidateDto(BaseModel):
    id: str
    source_id: str
    target_id: str
    relationship_type: RelationshipType
    metadata: dict = Field(default_factory=dict)
    status: Literal["valid", "duplicate", "error"]
    errors: list[str] = Field(default_factory=list)


class IngestionJobDto(BaseModel):
    id: str
    workspace_id: str
    source_name: str
    source_format: str
    status: JobStatus
    stage: str
    progress: int = Field(ge=0, le=100)
    entity_count: int
    relationship_count: int
    valid_entity_count: int
    valid_relationship_count: int
    error_count: int
    duplicate_count: int
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None


class IngestionJobDetailDto(IngestionJobDto):
    entities: list[IngestionEntityCandidateDto]
    relationships: list[IngestionRelationshipCandidateDto]


class IngestionListDto(BaseModel):
    workspace_id: str
    items: list[IngestionJobDto]
    total: int
    offset: int
    limit: int


class IngestionApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    approve: bool
    comment: str = Field(default="", max_length=1000)

