import json
import uuid

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.logging import get_logger
from app.core.redis import RedisManager
from app.graph.filters import (
    clamp_depth,
    clamp_limit,
    resolve_entity_types,
    resolve_relationship_types,
)
from app.graph.models import ABSTRACTION_LEVEL_LABELS, EntityType, RelationshipType
from app.graph.repository import GraphRepository
from app.graph.schemas import (
    GraphEdgeOut,
    GraphExpandRequest,
    GraphNodeDetailResponse,
    GraphNodeListResponse,
    GraphNodeOut,
    GraphOverviewResponse,
    GraphRelationshipListResponse,
    GraphSearchResponse,
    GraphStatisticsResponse,
    GraphSubgraphRequest,
    GraphSubgraphResponse,
    GraphTraversalResponse,
    SeedDemoGraphResponse,
    TraversalDirection,
)
from app.graph.traversal import is_downstream_step, is_upstream_step, traverse_subgraph
from app.models.user import User
from app.models.workspace import Workspace, utc_now
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository

logger = get_logger(__name__)


class GraphService:
    """Enforces workspace authorization, caching, filtering, and graph traversal logic."""

    def __init__(
        self,
        *,
        graph_repo: GraphRepository,
        workspace_repo: WorkspaceRepository,
        activity_repo: ActivityRepository,
        redis_manager: RedisManager | None = None,
    ) -> None:
        self._graph_repo = graph_repo
        self._workspace_repo = workspace_repo
        self._activity_repo = activity_repo
        self._redis = redis_manager

    def _require_owned_workspace(
        self, workspace_id: str, current_user: User
    ) -> Workspace:
        try:
            ws_uuid = uuid.UUID(workspace_id)
        except ValueError as exc:
            raise NotFoundError("Workspace not found.") from exc

        workspace = self._workspace_repo.get_by_id(ws_uuid)
        if workspace is None or workspace.is_archived:
            raise NotFoundError("Workspace not found.")
        if workspace.owner_id != current_user.id:
            raise ForbiddenError("You do not have permission to access this workspace's graph.")
        return workspace

    async def _cache_get(self, key: str) -> str | None:
        if self._redis is None or not self._redis.is_configured:
            return None
        try:
            return await self._redis.client.get(key)
        except Exception:
            return None

    async def _cache_set(self, key: str, value: str, ttl_seconds: int = 30) -> None:
        if self._redis is None or not self._redis.is_configured:
            return
        try:
            await self._redis.client.set(key, value, ex=ttl_seconds)
        except Exception as exc:
            logger.debug("Redis graph cache skip: %s", exc)

    async def get_overview(
        self,
        *,
        workspace_id: str,
        current_user: User,
        abstraction_level: int = 2,
        limit: int = 80,
    ) -> GraphOverviewResponse:
        self._require_owned_workspace(workspace_id, current_user)
        safe_limit = clamp_limit(limit, maximum=200)
        cache_key = f"graph:overview:{workspace_id}:lvl:{abstraction_level}:lim:{safe_limit}"
        cached = await self._cache_get(cache_key)
        if cached:
            return GraphOverviewResponse.model_validate_json(cached)

        entity_types = resolve_entity_types(abstraction_level=abstraction_level)
        nodes, edges = await self._graph_repo.get_overview_subgraph(
            workspace_id=workspace_id,
            entity_types=entity_types,
            limit=safe_limit,
        )

        # Fallback: if level has no nodes yet, return top available entities up to safe_limit
        if not nodes:
            nodes, edges = await self._graph_repo.get_overview_subgraph(
                workspace_id=workspace_id,
                entity_types=None,
                limit=safe_limit,
            )

        stats = await self._graph_repo.get_statistics(workspace_id=workspace_id)
        response = GraphOverviewResponse(
            workspace_id=workspace_id,
            abstraction_level=abstraction_level,
            level_label=ABSTRACTION_LEVEL_LABELS.get(abstraction_level, "Enterprise Graph"),
            is_demo_dataset=stats.is_demo_dataset,
            nodes=nodes,
            edges=edges,
            total_nodes=stats.total_nodes,
            total_edges=stats.total_relationships,
        )
        await self._cache_set(cache_key, response.model_dump_json(), ttl_seconds=20)
        return response

    async def list_nodes(
        self,
        *,
        workspace_id: str,
        current_user: User,
        entity_types: list[EntityType] | None = None,
        abstraction_level: int | None = None,
        application: str | None = None,
        module: str | None = None,
        database_name: str | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> GraphNodeListResponse:
        self._require_owned_workspace(workspace_id, current_user)
        resolved_types = resolve_entity_types(
            entity_types=entity_types,
            abstraction_level=abstraction_level,
        )
        safe_limit = clamp_limit(limit, maximum=150)
        items, total = await self._graph_repo.list_nodes(
            workspace_id=workspace_id,
            entity_types=resolved_types,
            application=application,
            module=module,
            database_name=database_name,
            search=search.strip() if search else None,
            offset=max(0, offset),
            limit=safe_limit,
        )
        return GraphNodeListResponse(
            workspace_id=workspace_id,
            items=items,
            total=total,
            offset=max(0, offset),
            limit=safe_limit,
        )

    async def get_node_detail(
        self, *, workspace_id: str, node_id: str, current_user: User
    ) -> GraphNodeDetailResponse:
        self._require_owned_workspace(workspace_id, current_user)
        center, incoming, outgoing, connected = await self._graph_repo.get_node_with_incidents(
            workspace_id=workspace_id,
            node_id=node_id,
        )
        if center is None:
            raise NotFoundError(f"Graph entity '{node_id}' was not found in this workspace.")

        return GraphNodeDetailResponse(
            node=center,
            incoming_relationships=incoming,
            outgoing_relationships=outgoing,
            connected_nodes=connected,
            connected_count=len(connected),
        )

    async def get_neighbors(
        self,
        *,
        workspace_id: str,
        node_id: str,
        current_user: User,
        direction: TraversalDirection = "all",
        limit: int = 50,
    ) -> GraphTraversalResponse:
        self._require_owned_workspace(workspace_id, current_user)
        safe_limit = clamp_limit(limit, maximum=150)
        nodes_map, all_edges = await self._graph_repo.get_workspace_snapshot(
            workspace_id=workspace_id
        )
        if node_id not in nodes_map:
            raise NotFoundError(f"Graph entity '{node_id}' was not found in this workspace.")

        nodes, edges = traverse_subgraph(
            root_node_id=node_id,
            nodes_by_id=nodes_map,
            edges=all_edges,
            direction=direction,
            depth=1,
            limit=safe_limit,
        )
        return GraphTraversalResponse(
            workspace_id=workspace_id,
            root_node_id=node_id,
            direction=direction,
            depth=1,
            nodes=nodes,
            edges=edges,
        )

    async def traverse_dependencies(
        self,
        *,
        workspace_id: str,
        node_id: str,
        current_user: User,
        direction: TraversalDirection,
        depth: int = 2,
        limit: int = 100,
    ) -> GraphTraversalResponse:
        self._require_owned_workspace(workspace_id, current_user)
        safe_depth = clamp_depth(depth, maximum=5)
        safe_limit = clamp_limit(limit, maximum=200)

        nodes_map, all_edges = await self._graph_repo.get_workspace_snapshot(
            workspace_id=workspace_id
        )
        if node_id not in nodes_map:
            raise NotFoundError(f"Graph entity '{node_id}' was not found in this workspace.")

        nodes, edges = traverse_subgraph(
            root_node_id=node_id,
            nodes_by_id=nodes_map,
            edges=all_edges,
            direction=direction,
            depth=safe_depth,
            limit=safe_limit,
        )
        return GraphTraversalResponse(
            workspace_id=workspace_id,
            root_node_id=node_id,
            direction=direction,
            depth=safe_depth,
            nodes=nodes,
            edges=edges,
        )

    async def list_relationships(
        self,
        *,
        workspace_id: str,
        current_user: User,
        relationship_types: list[RelationshipType] | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> GraphRelationshipListResponse:
        self._require_owned_workspace(workspace_id, current_user)
        safe_limit = clamp_limit(limit, maximum=200)
        resolved = resolve_relationship_types(relationship_types)
        items, total = await self._graph_repo.list_relationships(
            workspace_id=workspace_id,
            relationship_types=resolved,
            offset=max(0, offset),
            limit=safe_limit,
        )
        return GraphRelationshipListResponse(
            workspace_id=workspace_id,
            items=items,
            total=total,
            offset=max(0, offset),
            limit=safe_limit,
        )

    async def search_entities(
        self,
        *,
        workspace_id: str,
        query: str,
        current_user: User,
        entity_types: list[EntityType] | None = None,
        limit: int = 25,
    ) -> GraphSearchResponse:
        ws = self._require_owned_workspace(workspace_id, current_user)
        cleaned = query.strip()
        if not cleaned:
            return GraphSearchResponse(workspace_id=workspace_id, query="", items=[])

        resolved = resolve_entity_types(entity_types=entity_types)
        items = await self._graph_repo.search_nodes(
            workspace_id=workspace_id,
            query=cleaned,
            entity_types=resolved,
            limit=clamp_limit(limit, maximum=100),
        )
        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=ws.id,
            activity_type="graph_search",
            summary=f"Searched graph entities for '{cleaned}'",
            target_path="/app/explorer",
        )
        return GraphSearchResponse(workspace_id=workspace_id, query=cleaned, items=items)

    async def expand_node(
        self, payload: GraphExpandRequest, current_user: User
    ) -> GraphSubgraphResponse:
        ws = self._require_owned_workspace(payload.workspace_id, current_user)
        nodes_map, all_edges = await self._graph_repo.get_workspace_snapshot(
            workspace_id=payload.workspace_id
        )
        if payload.node_id not in nodes_map:
            raise NotFoundError(f"Graph entity '{payload.node_id}' was not found in this workspace.")

        allowed_entity_types = resolve_entity_types(entity_types=payload.entity_types)
        allowed_rel_types = resolve_relationship_types(payload.relationship_types)

        filtered_edges = [
            e
            for e in all_edges
            if (allowed_rel_types is None or e.relationship_type.value in allowed_rel_types)
        ]

        discovered_nodes, discovered_edges = traverse_subgraph(
            root_node_id=payload.node_id,
            nodes_by_id=nodes_map,
            edges=filtered_edges,
            direction=payload.direction,
            depth=clamp_depth(payload.depth, maximum=3),
            limit=clamp_limit(payload.limit, maximum=200),
        )

        existing_set = set(payload.existing_node_ids)
        new_nodes = [
            n
            for n in discovered_nodes
            if n.id not in existing_set
            and (allowed_entity_types is None or n.entity_type.value in allowed_entity_types)
        ]
        # Ensure edges connect to either existing or newly returned nodes
        valid_ids = existing_set | {n.id for n in new_nodes} | {payload.node_id}
        new_edges = [
            e for e in discovered_edges if e.source in valid_ids and e.target in valid_ids
        ]

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=ws.id,
            activity_type="graph_expand",
            summary=f"Expanded entity '{nodes_map[payload.node_id].name}'",
            target_path="/app/explorer",
        )
        return GraphSubgraphResponse(
            workspace_id=payload.workspace_id,
            nodes=new_nodes,
            edges=new_edges,
            truncated=len(new_nodes) >= payload.limit,
        )

    async def get_subgraph(
        self, payload: GraphSubgraphRequest, current_user: User
    ) -> GraphSubgraphResponse:
        self._require_owned_workspace(payload.workspace_id, current_user)
        nodes_map, all_edges = await self._graph_repo.get_workspace_snapshot(
            workspace_id=payload.workspace_id
        )

        allowed_types = resolve_entity_types(
            entity_types=payload.entity_types,
            abstraction_level=payload.abstraction_level,
        )
        allowed_rel_types = resolve_relationship_types(payload.relationship_types)

        def _matches_node(node: GraphNodeOut) -> bool:
            if allowed_types is not None and node.entity_type.value not in allowed_types:
                return False
            if payload.application and node.application != payload.application:
                return False
            if payload.module and node.module != payload.module:
                return False
            if payload.database_name and node.database_name != payload.database_name:
                return False
            return True

        filtered_edges = [
            e
            for e in all_edges
            if allowed_rel_types is None or e.relationship_type.value in allowed_rel_types
        ]

        if payload.root_node_id:
            if payload.root_node_id not in nodes_map:
                raise NotFoundError(
                    f"Graph entity '{payload.root_node_id}' was not found in this workspace."
                )
            nodes, edges = traverse_subgraph(
                root_node_id=payload.root_node_id,
                nodes_by_id=nodes_map,
                edges=filtered_edges,
                direction=payload.direction,
                depth=clamp_depth(payload.depth, maximum=5),
                limit=clamp_limit(payload.limit, maximum=250),
            )
            matched_nodes = [
                n for n in nodes if n.id == payload.root_node_id or _matches_node(n)
            ]
            matched_ids = {n.id for n in matched_nodes}
            matched_edges = [
                e for e in edges if e.source in matched_ids and e.target in matched_ids
            ]
            return GraphSubgraphResponse(
                workspace_id=payload.workspace_id,
                nodes=matched_nodes,
                edges=matched_edges,
                truncated=len(matched_nodes) >= payload.limit,
            )

        matched_nodes = [n for n in nodes_map.values() if _matches_node(n)][
            : clamp_limit(payload.limit, maximum=250)
        ]
        matched_ids = {n.id for n in matched_nodes}
        matched_edges: list[GraphEdgeOut] = []
        for edge in filtered_edges:
            if edge.source in matched_ids and edge.target in matched_ids:
                if payload.direction == "all":
                    matched_edges.append(edge)
                elif payload.direction == "upstream" and (
                    is_upstream_step(edge, edge.source) or is_upstream_step(edge, edge.target)
                ):
                    matched_edges.append(edge)
                elif payload.direction == "downstream" and (
                    is_downstream_step(edge, edge.source)
                    or is_downstream_step(edge, edge.target)
                ):
                    matched_edges.append(edge)

        return GraphSubgraphResponse(
            workspace_id=payload.workspace_id,
            nodes=matched_nodes,
            edges=matched_edges,
            truncated=len(matched_nodes) >= payload.limit,
        )

    async def get_statistics(
        self, *, workspace_id: str, current_user: User
    ) -> GraphStatisticsResponse:
        self._require_owned_workspace(workspace_id, current_user)
        return await self._graph_repo.get_statistics(workspace_id=workspace_id)

    async def seed_demo_graph(
        self, *, workspace_id: str, current_user: User
    ) -> SeedDemoGraphResponse:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        nodes_count, rels_count = await self._graph_repo.seed_demo_dataset(
            workspace_id=workspace_id
        )

        # Synchronize MySQL workspace summary metrics with seeded Neo4j demonstration counts
        workspace.graph_status = "connected"
        workspace.data_source_status = "demo_enterprise_dataset"
        workspace.data_source_count = 1
        workspace.entity_count = nodes_count
        workspace.relationship_count = rels_count
        workspace.last_synced_at = utc_now()

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="demo_graph_seeded",
            summary=f"Loaded labelled demonstration graph ({nodes_count} entities, {rels_count} relationships)",
            target_path="/app/explorer",
        )

        # Clear cached overview entries for this workspace if Redis is configured
        if self._redis is not None and self._redis.is_configured:
            try:
                for lvl in range(1, 6):
                    await self._redis.client.delete(
                        f"graph:overview:{workspace_id}:lvl:{lvl}:lim:80"
                    )
            except Exception:
                pass

        return SeedDemoGraphResponse(
            workspace_id=workspace_id,
            nodes_created=nodes_count,
            relationships_created=rels_count,
            is_demo_dataset=True,
            message=f"Seeded labelled demonstration dataset ({nodes_count} entities, {rels_count} relationships).",
        )
