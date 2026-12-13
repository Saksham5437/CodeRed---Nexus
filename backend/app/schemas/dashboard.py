import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.workspace import WorkspaceOut


class DashboardMetricsOut(BaseModel):
    graph_connected: bool
    total_entities: int | None
    total_relationships: int | None
    connected_data_sources: int
    recent_explorations: int


class DashboardOverviewResponse(BaseModel):
    user_first_name: str
    user_full_name: str
    active_workspace: WorkspaceOut | None
    workspace_count: int
    metrics: DashboardMetricsOut


class ActivityItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID | None
    activity_type: str
    summary: str
    target_path: str | None
    created_at: datetime


class ActivityListResponse(BaseModel):
    items: list[ActivityItemOut]
