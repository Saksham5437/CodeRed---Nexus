import uuid

from app.models.user import User
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository
from app.schemas.search import GlobalSearchResponse, SearchResultItemOut, SearchScope
from app.services.base import BaseService


class SearchService(BaseService):
    """Global search boundary across authorized workspaces and future graph entities."""

    def __init__(
        self,
        workspace_repo: WorkspaceRepository,
        activity_repo: ActivityRepository,
    ) -> None:
        self._workspace_repo = workspace_repo
        self._activity_repo = activity_repo

    def search(
        self,
        *,
        current_user: User,
        query: str,
        scope: SearchScope = "all",
        workspace_id: uuid.UUID | None = None,
    ) -> GlobalSearchResponse:
        cleaned = query.strip()
        items: list[SearchResultItemOut] = []

        if cleaned and scope in ("all", "workspaces"):
            matching_workspaces = self._workspace_repo.search_for_owner(
                current_user.id, cleaned
            )
            for ws in matching_workspaces:
                items.append(
                    SearchResultItemOut(
                        id=str(ws.id),
                        category="workspace",
                        title=ws.name,
                        subtitle=ws.description or "Authorized workspace",
                        target_path="/app/workspaces",
                        workspace_id=ws.id,
                    )
                )

        if cleaned:
            self._activity_repo.create(
                user_id=current_user.id,
                workspace_id=workspace_id,
                activity_type="search_query",
                summary=f"Searched '{cleaned}' ({scope})",
                target_path="/app/search",
            )

        return GlobalSearchResponse(
            query=cleaned,
            scope=scope,
            graph_connected=False,
            items=items,
        )
