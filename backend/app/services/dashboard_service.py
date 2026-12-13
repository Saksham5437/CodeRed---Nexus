import uuid

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.repositories.workspace_repository import (
    ActivityRepository,
    PreferenceRepository,
    WorkspaceRepository,
)
from app.schemas.dashboard import (
    ActivityItemOut,
    ActivityListResponse,
    DashboardMetricsOut,
    DashboardOverviewResponse,
)
from app.services.base import BaseService
from app.services.workspace_service import WorkspaceService


class DashboardService(BaseService):
    """Provides real workspace metrics and activity without fabricated numbers."""

    def __init__(
        self,
        workspace_repo: WorkspaceRepository,
        activity_repo: ActivityRepository,
        preference_repo: PreferenceRepository,
    ) -> None:
        self._workspace_repo = workspace_repo
        self._activity_repo = activity_repo
        self._preference_repo = preference_repo

    def get_overview(
        self, current_user: User, workspace_id: uuid.UUID | None = None
    ) -> DashboardOverviewResponse:
        workspaces = self._workspace_repo.list_for_owner(current_user.id)
        pref = self._preference_repo.get_or_create(current_user.id)

        selected_workspace = None
        if workspace_id is not None:
            candidate = self._workspace_repo.get_by_id(workspace_id)
            if candidate is None or candidate.is_archived:
                raise NotFoundError("Workspace not found.")
            if candidate.owner_id != current_user.id:
                raise ForbiddenError("You do not have permission to access this workspace.")
            selected_workspace = candidate
        elif pref.active_workspace_id is not None:
            selected_workspace = next(
                (ws for ws in workspaces if ws.id == pref.active_workspace_id),
                None,
            )

        if selected_workspace is None and workspaces:
            selected_workspace = workspaces[0]

        recent_explorations = self._activity_repo.count_recent_explorations(
            current_user.id,
            workspace_id=selected_workspace.id if selected_workspace else None,
        )

        graph_connected = bool(
            selected_workspace and selected_workspace.graph_status == "connected"
        )

        metrics = DashboardMetricsOut(
            graph_connected=graph_connected,
            total_entities=selected_workspace.entity_count if selected_workspace else None,
            total_relationships=(
                selected_workspace.relationship_count if selected_workspace else None
            ),
            connected_data_sources=(
                selected_workspace.data_source_count if selected_workspace else 0
            ),
            recent_explorations=recent_explorations,
        )

        first_name = current_user.full_name.strip().split(" ")[0] or current_user.full_name

        return DashboardOverviewResponse(
            user_first_name=first_name,
            user_full_name=current_user.full_name,
            active_workspace=(
                WorkspaceService.to_out(
                    selected_workspace,
                    owner_name=current_user.full_name,
                    active_workspace_id=selected_workspace.id,
                )
                if selected_workspace
                else None
            ),
            workspace_count=len(workspaces),
            metrics=metrics,
        )

    def get_activity(
        self,
        current_user: User,
        workspace_id: uuid.UUID | None = None,
        limit: int = 20,
    ) -> ActivityListResponse:
        if workspace_id is not None:
            ws = self._workspace_repo.get_by_id(workspace_id)
            if ws is None or ws.is_archived:
                raise NotFoundError("Workspace not found.")
            if ws.owner_id != current_user.id:
                raise ForbiddenError("You do not have permission to access this workspace.")

        items = self._activity_repo.list_recent_for_user(
            current_user.id,
            workspace_id=workspace_id,
            limit=limit,
        )
        return ActivityListResponse(
            items=[ActivityItemOut.model_validate(item) for item in items]
        )
