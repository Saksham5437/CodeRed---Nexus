import uuid

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import (
    ActivityRepository,
    NotificationRepository,
    PreferenceRepository,
    WorkspaceRepository,
)
from app.schemas.workspace import (
    WorkspaceCreateRequest,
    WorkspaceListResponse,
    WorkspaceOut,
    WorkspaceUpdateRequest,
)
from app.services.base import BaseService


class WorkspaceService(BaseService):
    """Domain orchestration for workspace CRUD, switching, and strict ownership authorization."""

    def __init__(
        self,
        workspace_repo: WorkspaceRepository,
        activity_repo: ActivityRepository,
        preference_repo: PreferenceRepository,
        notification_repo: NotificationRepository,
    ) -> None:
        self._workspace_repo = workspace_repo
        self._activity_repo = activity_repo
        self._preference_repo = preference_repo
        self._notification_repo = notification_repo

    @staticmethod
    def to_out(
        workspace: Workspace,
        *,
        owner_name: str,
        active_workspace_id: uuid.UUID | None,
    ) -> WorkspaceOut:
        return WorkspaceOut(
            id=workspace.id,
            owner_id=workspace.owner_id,
            owner_name=owner_name,
            name=workspace.name,
            description=workspace.description,
            graph_status=workspace.graph_status,  # type: ignore[arg-type]
            data_source_status=workspace.data_source_status,
            last_synced_at=workspace.last_synced_at,
            entity_count=workspace.entity_count,
            relationship_count=workspace.relationship_count,
            data_source_count=workspace.data_source_count,
            is_archived=workspace.is_archived,
            is_active_context=(workspace.id == active_workspace_id),
            created_at=workspace.created_at,
            updated_at=workspace.updated_at,
        )

    def _require_owned_workspace(
        self, workspace_id: uuid.UUID, current_user: User
    ) -> Workspace:
        workspace = self._workspace_repo.get_by_id(workspace_id)
        if workspace is None or workspace.is_archived:
            raise NotFoundError("Workspace not found.")
        if workspace.owner_id != current_user.id:
            raise ForbiddenError("You do not have permission to access this workspace.")
        return workspace

    def list_workspaces(
        self, current_user: User, *, include_archived: bool = False
    ) -> WorkspaceListResponse:
        pref = self._preference_repo.get_or_create(current_user.id)
        workspaces = self._workspace_repo.list_for_owner(
            current_user.id, include_archived=include_archived
        )

        active_id = pref.active_workspace_id
        active_exists = any(ws.id == active_id and not ws.is_archived for ws in workspaces)
        if not active_exists:
            non_archived = [ws for ws in workspaces if not ws.is_archived]
            active_id = non_archived[0].id if non_archived else None
            if pref.active_workspace_id != active_id:
                pref.active_workspace_id = active_id

        return WorkspaceListResponse(
            items=[
                self.to_out(
                    ws,
                    owner_name=current_user.full_name,
                    active_workspace_id=active_id,
                )
                for ws in workspaces
            ],
            active_workspace_id=active_id,
        )

    def create_workspace(
        self, current_user: User, payload: WorkspaceCreateRequest
    ) -> WorkspaceOut:
        workspace = self._workspace_repo.create(
            owner_id=current_user.id,
            name=payload.name,
            description=payload.description,
        )
        pref = self._preference_repo.get_or_create(current_user.id)
        pref.active_workspace_id = workspace.id

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="workspace_created",
            summary=f"Created workspace '{workspace.name}'",
            target_path="/app/workspaces",
        )

        if pref.notify_workspace_events:
            self._notification_repo.create(
                user_id=current_user.id,
                level="success",
                title="Workspace created",
                message=f"'{workspace.name}' is now your active workspace.",
            )

        return self.to_out(
            workspace,
            owner_name=current_user.full_name,
            active_workspace_id=pref.active_workspace_id,
        )

    def get_workspace(self, workspace_id: uuid.UUID, current_user: User) -> WorkspaceOut:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        pref = self._preference_repo.get_or_create(current_user.id)
        return self.to_out(
            workspace,
            owner_name=current_user.full_name,
            active_workspace_id=pref.active_workspace_id,
        )

    def update_workspace(
        self,
        workspace_id: uuid.UUID,
        current_user: User,
        payload: WorkspaceUpdateRequest,
    ) -> WorkspaceOut:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        if payload.name is not None:
            workspace.name = payload.name
        if payload.description is not None:
            workspace.description = payload.description

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="workspace_updated",
            summary=f"Updated workspace '{workspace.name}'",
            target_path="/app/workspaces",
        )
        self._workspace_repo.session.flush()
        self._workspace_repo.session.refresh(workspace)

        pref = self._preference_repo.get_or_create(current_user.id)
        return self.to_out(
            workspace,
            owner_name=current_user.full_name,
            active_workspace_id=pref.active_workspace_id,
        )

    def activate_workspace(
        self, workspace_id: uuid.UUID, current_user: User
    ) -> WorkspaceOut:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        pref = self._preference_repo.get_or_create(current_user.id)
        pref.active_workspace_id = workspace.id

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="workspace_switched",
            summary=f"Switched active workspace to '{workspace.name}'",
            target_path="/app",
        )

        return self.to_out(
            workspace,
            owner_name=current_user.full_name,
            active_workspace_id=pref.active_workspace_id,
        )

    def archive_workspace(self, workspace_id: uuid.UUID, current_user: User) -> None:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        workspace.is_archived = True

        pref = self._preference_repo.get_or_create(current_user.id)
        if pref.active_workspace_id == workspace.id:
            remaining = [
                ws
                for ws in self._workspace_repo.list_for_owner(current_user.id)
                if ws.id != workspace.id and not ws.is_archived
            ]
            pref.active_workspace_id = remaining[0].id if remaining else None

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="workspace_archived",
            summary=f"Archived workspace '{workspace.name}'",
            target_path="/app/workspaces",
        )
