import uuid

from app.core.exceptions import ForbiddenError, NotFoundError
from app.graph.repository import GraphRepository
from app.graph.schemas import GraphNodeOut
from app.impact_analysis.evidence_builder import evidence_for
from app.impact_analysis.impact_classifier import classify
from app.impact_analysis.path_analyzer import build_paths
from app.impact_analysis.repository import ImpactAnalysisRepository
from app.impact_analysis.report_generator import generate
from app.impact_analysis.risk_engine import assess
from app.impact_analysis.schemas import (
    AffectedComponent, EntityPreviewResponse, ImpactAnalysisListResponse,
    ImpactAnalysisResponse, ImpactAnalyzeRequest, ImpactPathResponse,
)
from app.impact_analysis.traversal_engine import traverse
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import WorkspaceRepository


class ImpactAnalysisService:
    """Coordinates read-only Neo4j analysis and workspace-scoped MySQL history."""

    def __init__(self, *, graph_repo: GraphRepository, workspace_repo: WorkspaceRepository,
                 analysis_repo: ImpactAnalysisRepository) -> None:
        self._graph = graph_repo
        self._workspaces = workspace_repo
        self._analyses = analysis_repo

    def _workspace(self, workspace_id: str, user: User) -> Workspace:
        try:
            parsed = uuid.UUID(workspace_id)
        except ValueError as exc:
            raise NotFoundError("Workspace not found.") from exc
        workspace = self._workspaces.get_by_id(parsed)
        if workspace is None or workspace.is_archived:
            raise NotFoundError("Workspace not found.")
        if workspace.owner_id != user.id:
            raise ForbiddenError("You do not have permission to analyze this workspace.")
        return workspace

    async def preview(self, *, workspace_id: str, entity_id: str, user: User) -> EntityPreviewResponse:
        self._workspace(workspace_id, user)
        node, incoming, outgoing, neighbors = await self._graph.get_node_with_incidents(
            workspace_id=workspace_id, node_id=entity_id
        )
        if node is None:
            raise NotFoundError("Graph entity not found in this workspace.")
        return EntityPreviewResponse(workspace_id=workspace_id, entity=node,
            direct_relationship_count=len(incoming) + len(outgoing), incoming_relationships=incoming,
            outgoing_relationships=outgoing, connected_nodes=neighbors)

    async def analyze(self, *, payload: ImpactAnalyzeRequest, user: User) -> ImpactAnalysisResponse:
        self._workspace(payload.workspace_id, user)
        nodes, edges = await self._graph.get_workspace_snapshot(workspace_id=payload.workspace_id, node_limit=500)
        entity = nodes.get(payload.entity_id)
        if entity is None:
            raise NotFoundError("Graph entity not found in this workspace.")
        if payload.relationship_types:
            valid_relationships = {edge.relationship_type.value for edge in edges}
            unknown = set(payload.relationship_types) - valid_relationships
            if unknown:
                # Unknown relationship filters simply produce a transparent empty result.
                edges = []
        traversal = traverse(root_id=entity.id, nodes=nodes, edges=edges, direction=payload.direction,
                             depth=payload.depth, entity_types=payload.entity_types,
                             relationship_types=payload.relationship_types)
        paths = build_paths(entity.id, traversal, nodes)
        affected: list[AffectedComponent] = []
        tuples: list[tuple[GraphNodeOut, int, list[str]]] = []
        for node_id, depth in traversal.depth_by_node.items():
            if node_id == entity.id:
                continue
            relationship_types: list[str] = []
            current = node_id
            while current != entity.id and current in traversal.parent_by_node:
                parent, edge = traversal.parent_by_node[current]
                relationship_types.append(edge.relationship_type.value)
                current = parent
            relationship_types.reverse()
            node = nodes[node_id]
            tuples.append((node, depth, relationship_types))
            classification = classify(depth, relationship_types, node.metadata)
            affected.append(AffectedComponent(node=node, classification=classification, depth=depth,
                relationship_path=[nodes[item].name for item in next((p.node_ids for p in paths if p.target_id == node_id), [entity.id, node_id]) if item in nodes],
                relationship_types=relationship_types, criticality=str(node.metadata.get("criticality")) if node.metadata.get("criticality") is not None else None,
                evidence_status="confirmed" if relationship_types else "insufficient",
                evidence=evidence_for(node, relationship_types, depth)))
        risk = assess(affected=tuples, paths=len(paths))
        recommendations = list(risk.recommended_actions)
        if not affected:
            recommendations.append("No graph-backed dependencies were found at the selected depth and direction.")
        result = generate(workspace_id=payload.workspace_id, entity=entity, change_type=payload.change_type,
            change_description=payload.change_description, depth=payload.depth, direction=payload.direction,
            nodes=[entity, *(item.node for item in affected)], edges=list(traversal.edges.values()),
            affected_components=affected, paths=paths, risk=risk, recommendations=recommendations)
        stored = self._analyses.add(user_id=user.id, workspace_id=uuid.UUID(payload.workspace_id),
            name=f"{entity.name} · {payload.change_type}", entity_name=entity.name,
            change_type=payload.change_type, request_payload=payload.model_dump(mode="json"),
            result_payload=result.model_dump(mode="json"))
        result.id = str(stored.id)
        return result

    def list_analyses(self, *, workspace_id: str, user: User, offset: int, limit: int) -> ImpactAnalysisListResponse:
        self._workspace(workspace_id, user)
        return self._analyses.list(user_id=user.id, workspace_id=uuid.UUID(workspace_id), offset=offset, limit=limit)

    def get_analysis(self, *, analysis_id: str, user: User) -> ImpactAnalysisResponse:
        try:
            parsed = uuid.UUID(analysis_id)
        except ValueError as exc:
            raise NotFoundError("Impact analysis not found.") from exc
        item = self._analyses.get_owned(parsed, user.id)
        if item is None:
            raise NotFoundError("Impact analysis not found.")
        self._workspace(str(item.workspace_id), user)
        return ImpactAnalysisResponse.model_validate({**item.result_payload, "id": str(item.id)})

    def delete_analysis(self, *, analysis_id: str, user: User) -> None:
        try:
            parsed = uuid.UUID(analysis_id)
        except ValueError as exc:
            raise NotFoundError("Impact analysis not found.") from exc
        item = self._analyses.get_owned(parsed, user.id)
        if item is None:
            raise NotFoundError("Impact analysis not found.")
        self._workspace(str(item.workspace_id), user)
        self._analyses.delete(item)

    def paths(self, *, analysis_id: str, user: User) -> ImpactPathResponse:
        analysis = self.get_analysis(analysis_id=analysis_id, user=user)
        return ImpactPathResponse(analysis_id=analysis_id, paths=analysis.paths)

