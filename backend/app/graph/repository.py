from collections import Counter
from typing import Any

from app.graph import queries
from app.graph.connection import GraphDatabaseError, Neo4jConnectionManager
from app.graph.schemas import GraphEdgeOut, GraphNodeOut, GraphStatisticsResponse
from app.graph.seed import DEMO_NODES, DEMO_RELATIONSHIPS
from app.graph.serializers import serialize_edge, serialize_node


class GraphRepository:
    """Executes validated, parameterized Cypher operations against Neo4j."""

    def __init__(self, conn: Neo4jConnectionManager) -> None:
        self._conn = conn

    async def get_overview_subgraph(
        self,
        *,
        workspace_id: str,
        entity_types: list[str] | None,
        limit: int,
    ) -> tuple[list[GraphNodeOut], list[GraphEdgeOut]]:
        async def _work(session: Any) -> tuple[list[GraphNodeOut], list[GraphEdgeOut]]:
            res = await session.run(
                queries.OVERVIEW_NODES,
                workspace_id=workspace_id,
                entity_types=entity_types,
                limit=limit,
                timeout=self._conn.query_timeout,
            )
            records = await res.data()
            nodes = [serialize_node(row["n"]) for row in records if row.get("n") is not None]
            if not nodes:
                return [], []

            node_ids = [n.id for n in nodes]
            edge_res = await session.run(
                queries.EDGES_BETWEEN_NODE_IDS,
                workspace_id=workspace_id,
                node_ids=node_ids,
                relationship_types=None,
                limit=max(limit * 3, 150),
                timeout=self._conn.query_timeout,
            )
            edge_rows = await edge_res.data()
            edges = [
                serialize_edge(
                    row["r"],
                    source_id=str(row["source_id"]),
                    target_id=str(row["target_id"]),
                )
                for row in edge_rows
                if row.get("r") is not None
            ]
            return nodes, edges

        try:
            return await self._conn.execute_read(_work)
        except GraphDatabaseError:
            raise
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to query Neo4j overview: {exc}") from exc

    async def list_nodes(
        self,
        *,
        workspace_id: str,
        entity_types: list[str] | None,
        application: str | None,
        module: str | None,
        database_name: str | None,
        search: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[GraphNodeOut], int]:
        async def _work(session: Any) -> tuple[list[GraphNodeOut], int]:
            params = {
                "workspace_id": workspace_id,
                "entity_types": entity_types,
                "application": application,
                "module": module,
                "database_name": database_name,
                "search": search,
                "offset": offset,
                "limit": limit,
            }
            res = await session.run(
                queries.LIST_NODES_PAGINATED, **params, timeout=self._conn.query_timeout
            )
            rows = await res.data()
            count_res = await session.run(
                queries.COUNT_NODES_FILTERED, **params, timeout=self._conn.query_timeout
            )
            count_row = await count_res.single()
            total = int(count_row["total"]) if count_row else 0
            nodes = [serialize_node(row["n"]) for row in rows if row.get("n") is not None]
            return nodes, total

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to list graph nodes: {exc}") from exc

    async def get_node_with_incidents(
        self, *, workspace_id: str, node_id: str
    ) -> tuple[
        GraphNodeOut | None,
        list[GraphEdgeOut],
        list[GraphEdgeOut],
        list[GraphNodeOut],
    ]:
        async def _work(
            session: Any,
        ) -> tuple[
            GraphNodeOut | None,
            list[GraphEdgeOut],
            list[GraphEdgeOut],
            list[GraphNodeOut],
        ]:
            res = await session.run(
                queries.GET_NODE_INCIDENT_EDGES,
                workspace_id=workspace_id,
                node_id=node_id,
                timeout=self._conn.query_timeout,
            )
            row = await res.single()
            if row is None or row.get("n") is None:
                return None, [], [], []

            center = serialize_node(row["n"])
            outgoing: list[GraphEdgeOut] = []
            incoming: list[GraphEdgeOut] = []
            neighbors: dict[str, GraphNodeOut] = {}

            for item in row.get("outgoing") or []:
                if item.get("rel") is not None and item.get("neighbor") is not None:
                    outgoing.append(
                        serialize_edge(
                            item["rel"],
                            source_id=str(item["src"]),
                            target_id=str(item["dst"]),
                        )
                    )
                    n_out = serialize_node(item["neighbor"])
                    neighbors[n_out.id] = n_out

            for item in row.get("incoming") or []:
                if item.get("rel") is not None and item.get("neighbor") is not None:
                    incoming.append(
                        serialize_edge(
                            item["rel"],
                            source_id=str(item["src"]),
                            target_id=str(item["dst"]),
                        )
                    )
                    n_in = serialize_node(item["neighbor"])
                    neighbors[n_in.id] = n_in

            return center, incoming, outgoing, list(neighbors.values())

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to retrieve node details: {exc}") from exc

    async def list_relationships(
        self,
        *,
        workspace_id: str,
        relationship_types: list[str] | None,
        offset: int,
        limit: int,
    ) -> tuple[list[GraphEdgeOut], int]:
        async def _work(session: Any) -> tuple[list[GraphEdgeOut], int]:
            params = {
                "workspace_id": workspace_id,
                "relationship_types": relationship_types,
                "offset": offset,
                "limit": limit,
            }
            res = await session.run(
                queries.LIST_RELATIONSHIPS_PAGINATED,
                **params,
                timeout=self._conn.query_timeout,
            )
            rows = await res.data()
            count_res = await session.run(
                queries.COUNT_RELATIONSHIPS_FILTERED,
                **params,
                timeout=self._conn.query_timeout,
            )
            count_row = await count_res.single()
            total = int(count_row["total"]) if count_row else 0
            edges = [
                serialize_edge(
                    row["r"],
                    source_id=str(row["source_id"]),
                    target_id=str(row["target_id"]),
                )
                for row in rows
                if row.get("r") is not None
            ]
            return edges, total

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to list relationships: {exc}") from exc

    async def search_nodes(
        self,
        *,
        workspace_id: str,
        query: str,
        entity_types: list[str] | None,
        limit: int,
    ) -> list[GraphNodeOut]:
        async def _work(session: Any) -> list[GraphNodeOut]:
            res = await session.run(
                queries.SEARCH_NODES,
                workspace_id=workspace_id,
                search_query=query,
                entity_types=entity_types,
                limit=limit,
                timeout=self._conn.query_timeout,
            )
            rows = await res.data()
            return [serialize_node(row["n"]) for row in rows if row.get("n") is not None]

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to search graph nodes: {exc}") from exc

    async def get_workspace_snapshot(
        self, *, workspace_id: str, node_limit: int = 500
    ) -> tuple[dict[str, GraphNodeOut], list[GraphEdgeOut]]:
        async def _work(
            session: Any,
        ) -> tuple[dict[str, GraphNodeOut], list[GraphEdgeOut]]:
            res = await session.run(
                queries.WORKSPACE_GRAPH_SNAPSHOT,
                workspace_id=workspace_id,
                node_limit=node_limit,
                timeout=self._conn.query_timeout,
            )
            row = await res.single()
            if row is None:
                return {}, []

            nodes_map: dict[str, GraphNodeOut] = {}
            for raw_n in row.get("nodes") or []:
                if raw_n is not None:
                    n = serialize_node(raw_n)
                    nodes_map[n.id] = n

            edges: list[GraphEdgeOut] = []
            seen_edges: set[str] = set()
            for raw_e in row.get("edges") or []:
                if raw_e.get("rel") is not None:
                    edge = serialize_edge(
                        raw_e["rel"],
                        source_id=str(raw_e["src"]),
                        target_id=str(raw_e["dst"]),
                    )
                    if edge.id not in seen_edges:
                        seen_edges.add(edge.id)
                        edges.append(edge)

            return nodes_map, edges

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to read workspace snapshot: {exc}") from exc

    async def get_workspace_entity_ids(self, *, workspace_id: str) -> set[str]:
        async def _work(session: Any) -> set[str]:
            result = await session.run(queries.LIST_WORKSPACE_ENTITY_IDS, workspace_id=workspace_id, timeout=self._conn.query_timeout)
            row = await result.single()
            return {str(item) for item in (row.get("ids") or [])} if row else set()
        return await self._conn.execute_read(_work)

    async def publish_ingestion(self, *, workspace_id: str, source_name: str, version: int, entities: list[dict], relationships: list[dict]) -> tuple[int, int]:
        import json

        entity_payload = [
            {**item, "metadata_json": json.dumps(item.get("metadata") or {}, separators=(",", ":"))}
            for item in entities
        ]
        relationship_payload = [
            {**item, "metadata_json": json.dumps(item.get("metadata") or {}, separators=(",", ":"))}
            for item in relationships
        ]

        async def _work(session: Any) -> tuple[int, int]:
            result = await session.run(queries.PUBLISH_INGESTION, workspace_id=workspace_id, source_name=source_name, version=version, entities=entity_payload, relationships=relationship_payload, timeout=self._conn.query_timeout)
            row = await result.single()
            return (int(row.get("entity_count") or 0), int(row.get("relationship_count") or 0)) if row else (0, 0)
        return await self._conn.execute_write(_work)

    async def get_statistics(self, *, workspace_id: str) -> GraphStatisticsResponse:
        async def _work(session: Any) -> GraphStatisticsResponse:
            res = await session.run(
                queries.GRAPH_STATISTICS,
                workspace_id=workspace_id,
                timeout=self._conn.query_timeout,
            )
            row = await res.single()
            if row is None:
                return GraphStatisticsResponse(
                    workspace_id=workspace_id,
                    total_nodes=0,
                    total_relationships=0,
                    entity_type_counts={},
                    relationship_type_counts={},
                    applications=[],
                    modules=[],
                    databases=[],
                    is_demo_dataset=False,
                )

            et_counts = dict(Counter(t for t in (row.get("entity_types") or []) if t))
            rt_counts = dict(Counter(t for t in (row.get("relationship_types") or []) if t))
            return GraphStatisticsResponse(
                workspace_id=workspace_id,
                total_nodes=int(row.get("total_nodes") or 0),
                total_relationships=int(row.get("total_relationships") or 0),
                entity_type_counts=et_counts,
                relationship_type_counts=rt_counts,
                applications=sorted(a for a in (row.get("apps") or []) if a),
                modules=sorted(m for m in (row.get("mods") or []) if m),
                databases=sorted(d for d in (row.get("dbs") or []) if d),
                is_demo_dataset=bool(row.get("has_demo", False)),
            )

        try:
            return await self._conn.execute_read(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to fetch graph statistics: {exc}") from exc

    async def seed_demo_dataset(self, *, workspace_id: str) -> tuple[int, int]:
        async def _work(session: Any) -> tuple[int, int]:
            node_res = await session.run(
                queries.MERGE_DEMO_NODES,
                workspace_id=workspace_id,
                nodes=DEMO_NODES,
                timeout=self._conn.query_timeout,
            )
            node_row = await node_res.single()
            rel_res = await session.run(
                queries.MERGE_DEMO_RELATIONSHIPS,
                workspace_id=workspace_id,
                relationships=DEMO_RELATIONSHIPS,
                timeout=self._conn.query_timeout,
            )
            rel_row = await rel_res.single()
            return (
                int(node_row["total"]) if node_row else len(DEMO_NODES),
                int(rel_row["total"]) if rel_row else len(DEMO_RELATIONSHIPS),
            )

        try:
            return await self._conn.execute_write(_work)
        except Exception as exc:
            if exc.__class__.__name__ == "ConfigurationError":
                raise
            raise GraphDatabaseError(f"Failed to seed demonstration graph: {exc}") from exc
