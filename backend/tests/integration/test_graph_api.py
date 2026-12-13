from collections import Counter
from collections.abc import Generator

import pytest
from fastapi import Depends
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints.graph import get_graph_service
from app.auth.security import create_access_token, hash_password
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.graph.models import ABSTRACTION_LEVEL_TYPES, EntityType, RelationshipType
from app.graph.schemas import GraphEdgeOut, GraphNodeOut, GraphStatisticsResponse
from app.graph.seed import DEMO_NODES, DEMO_RELATIONSHIPS
from app.graph.serializers import serialize_edge, serialize_node
from app.graph.service import GraphService
from app.main import create_application
from app.models import Base
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository


class InMemoryNeo4jGraphRepository:
    """In-memory Neo4j GraphRepository test double matching exact Neo4j serialization and scoping."""

    def __init__(self) -> None:
        self.nodes: dict[tuple[str, str], GraphNodeOut] = {}
        self.edges: dict[tuple[str, str], GraphEdgeOut] = {}

    async def seed_demo_dataset(self, *, workspace_id: str) -> tuple[int, int]:
        for raw in DEMO_NODES:
            node = serialize_node(
                {
                    "id": raw["id"],
                    "name": raw["name"],
                    "entity_type": raw["entity_type"],
                    "workspace_id": workspace_id,
                    "abstraction_level": raw["level"],
                    "application": raw["app"],
                    "module": raw["mod"],
                    "database_name": raw["db"],
                    "description": raw["desc"],
                    "source": raw["source"],
                    "is_demo": True,
                }
            )
            self.nodes[(workspace_id, node.id)] = node

        for rel in DEMO_RELATIONSHIPS:
            edge = serialize_edge(
                {
                    "id": rel["id"],
                    "workspace_id": workspace_id,
                    "relationship_type": rel["rel_type"],
                    "description": rel["desc"],
                    "is_demo": True,
                },
                source_id=rel["src"],
                target_id=rel["dst"],
            )
            self.edges[(workspace_id, edge.id)] = edge

        return len(DEMO_NODES), len(DEMO_RELATIONSHIPS)

    async def get_overview_subgraph(
        self, *, workspace_id: str, entity_types: list[str] | None, limit: int
    ) -> tuple[list[GraphNodeOut], list[GraphEdgeOut]]:
        nodes = [
            n
            for (ws, _), n in self.nodes.items()
            if ws == workspace_id
            and (entity_types is None or n.entity_type.value in entity_types)
        ][:limit]
        node_ids = {n.id for n in nodes}
        edges = [
            e
            for (ws, _), e in self.edges.items()
            if ws == workspace_id and e.source in node_ids and e.target in node_ids
        ]
        return nodes, edges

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
        matched = [
            n
            for (ws, _), n in self.nodes.items()
            if ws == workspace_id
            and (entity_types is None or n.entity_type.value in entity_types)
            and (application is None or n.application == application)
            and (module is None or n.module == module)
            and (database_name is None or n.database_name == database_name)
            and (
                search is None
                or search.lower() in n.name.lower()
                or search.lower() in n.description.lower()
            )
        ]
        matched.sort(key=lambda n: (n.abstraction_level, n.name))
        return matched[offset : offset + limit], len(matched)

    async def get_node_with_incidents(
        self, *, workspace_id: str, node_id: str
    ) -> tuple[
        GraphNodeOut | None,
        list[GraphEdgeOut],
        list[GraphEdgeOut],
        list[GraphNodeOut],
    ]:
        center = self.nodes.get((workspace_id, node_id))
        if center is None:
            return None, [], [], []

        incoming = [
            e
            for (ws, _), e in self.edges.items()
            if ws == workspace_id and e.target == node_id
        ]
        outgoing = [
            e
            for (ws, _), e in self.edges.items()
            if ws == workspace_id and e.source == node_id
        ]
        neighbor_ids = {e.source for e in incoming} | {e.target for e in outgoing}
        connected = [
            self.nodes[(workspace_id, nid)]
            for nid in neighbor_ids
            if (workspace_id, nid) in self.nodes
        ]
        return center, incoming, outgoing, connected

    async def list_relationships(
        self,
        *,
        workspace_id: str,
        relationship_types: list[str] | None,
        offset: int,
        limit: int,
    ) -> tuple[list[GraphEdgeOut], int]:
        matched = [
            e
            for (ws, _), e in self.edges.items()
            if ws == workspace_id
            and (
                relationship_types is None
                or e.relationship_type.value in relationship_types
            )
        ]
        return matched[offset : offset + limit], len(matched)

    async def search_nodes(
        self,
        *,
        workspace_id: str,
        query: str,
        entity_types: list[str] | None,
        limit: int,
    ) -> list[GraphNodeOut]:
        q = query.lower()
        return [
            n
            for (ws, _), n in self.nodes.items()
            if ws == workspace_id
            and (entity_types is None or n.entity_type.value in entity_types)
            and (q in n.name.lower() or q in n.description.lower() or q in n.id.lower())
        ][:limit]

    async def get_workspace_snapshot(
        self, *, workspace_id: str, node_limit: int = 500
    ) -> tuple[dict[str, GraphNodeOut], list[GraphEdgeOut]]:
        nodes_map = {
            nid: n
            for (ws, nid), n in self.nodes.items()
            if ws == workspace_id
        }
        edges = [
            e
            for (ws, _), e in self.edges.items()
            if ws == workspace_id and e.source in nodes_map and e.target in nodes_map
        ]
        return nodes_map, edges

    async def get_statistics(self, *, workspace_id: str) -> GraphStatisticsResponse:
        ws_nodes = [n for (ws, _), n in self.nodes.items() if ws == workspace_id]
        ws_edges = [e for (ws, _), e in self.edges.items() if ws == workspace_id]
        return GraphStatisticsResponse(
            workspace_id=workspace_id,
            total_nodes=len(ws_nodes),
            total_relationships=len(ws_edges),
            entity_type_counts=dict(Counter(n.entity_type.value for n in ws_nodes)),
            relationship_type_counts=dict(
                Counter(e.relationship_type.value for e in ws_edges)
            ),
            applications=sorted({n.application for n in ws_nodes if n.application}),
            modules=sorted({n.module for n in ws_nodes if n.module}),
            databases=sorted({n.database_name for n in ws_nodes if n.database_name}),
            is_demo_dataset=any(n.is_demo for n in ws_nodes),
        )


@pytest.fixture
async def graph_harness():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(
        bind=engine,
        class_=Session,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    test_settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        MYSQL_HOST="",
        JWT_SECRET_KEY="graph-test-jwt-secret-key-minimum-length",
    )
    app = create_application(settings=test_settings)
    fake_repo = InMemoryNeo4jGraphRepository()

    def override_db_session() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    def override_graph_service(db: Session = Depends(override_db_session)) -> GraphService:
        return GraphService(
            graph_repo=fake_repo,  # type: ignore[arg-type]
            workspace_repo=WorkspaceRepository(db),
            activity_repo=ActivityRepository(db),
        )

    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = lambda: test_settings
    app.dependency_overrides[get_graph_service] = override_graph_service

    with session_factory() as db:
        user_a = User(
            full_name="Ada Lovelace",
            email="ada@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        user_b = User(
            full_name="Alan Turing",
            email="alan@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        db.add_all([user_a, user_b])
        db.flush()

        ws_a = Workspace(
            owner_id=user_a.id,
            name="Enterprise Demo Scope",
            description="Customer & Order lineage",
        )
        ws_b = Workspace(
            owner_id=user_b.id,
            name="Isolated Workspace",
            description="Other user scope",
        )
        db.add_all([ws_a, ws_b])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)
        db.refresh(ws_a)
        db.refresh(ws_b)

    token_a = create_access_token(str(user_a.id), "user", test_settings)
    token_b = create_access_token(str(user_b.id), "user", test_settings)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield {
            "client": client,
            "ws_a_id": str(ws_a.id),
            "ws_b_id": str(ws_b.id),
            "headers_a": {"Authorization": f"Bearer {token_a}"},
            "headers_b": {"Authorization": f"Bearer {token_b}"},
        }

    engine.dispose()


async def test_unconfigured_neo4j_reports_503_honestly() -> None:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)

    test_settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        NEO4J_URI="",
        NEO4J_USERNAME="",
        NEO4J_PASSWORD="",
        JWT_SECRET_KEY="graph-unconfigured-test-secret-minimum-length",
    )
    app = create_application(settings=test_settings)

    def override_db() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_settings] = lambda: test_settings

    with session_factory() as db:
        u = User(
            full_name="Ada",
            email="ada@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        db.add(u)
        db.flush()
        ws = Workspace(owner_id=u.id, name="Empty", description="")
        db.add(ws)
        db.commit()
        db.refresh(u)
        db.refresh(ws)

    token = create_access_token(str(u.id), "user", test_settings)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        res = await client.get(
            f"/api/v1/graph/overview?workspace_id={ws.id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert res.status_code == 503
        assert res.json()["code"] == "CONFIGURATION_ERROR"

    engine.dispose()


async def test_graph_endpoints_auth_isolation_seed_traversal_and_expansion(
    graph_harness,
) -> None:
    client: AsyncClient = graph_harness["client"]
    ws_a = graph_harness["ws_a_id"]
    ws_b = graph_harness["ws_b_id"]
    headers_a = graph_harness["headers_a"]
    headers_b = graph_harness["headers_b"]

    # 1. Unauthenticated access rejected
    assert (await client.get(f"/api/v1/graph/overview?workspace_id={ws_a}")).status_code == 401

    # 2. Cross-user workspace isolation enforced
    assert (
        await client.get(
            f"/api/v1/graph/overview?workspace_id={ws_a}", headers=headers_b
        )
    ).status_code == 403
    assert (
        await client.post(
            "/api/v1/graph/demo-seed",
            headers=headers_b,
            json={"workspace_id": ws_a},
        )
    ).status_code == 403

    # 3. Empty workspace graph before seeding
    empty_ov = await client.get(
        f"/api/v1/graph/overview?workspace_id={ws_a}&abstraction_level=2",
        headers=headers_a,
    )
    assert empty_ov.status_code == 200
    assert empty_ov.json()["total_nodes"] == 0
    assert empty_ov.json()["nodes"] == []

    # 4. Seed demo dataset explicitly
    seed_res = await client.post(
        "/api/v1/graph/demo-seed",
        headers=headers_a,
        json={"workspace_id": ws_a},
    )
    assert seed_res.status_code == 200
    assert seed_res.json()["nodes_created"] == 16
    assert seed_res.json()["relationships_created"] == 23
    assert seed_res.json()["is_demo_dataset"] is True

    # Workspace B remains isolated & empty
    b_stats = await client.get(
        f"/api/v1/graph/statistics?workspace_id={ws_b}", headers=headers_b
    )
    assert b_stats.status_code == 200
    assert b_stats.json()["total_nodes"] == 0

    # 5. Overview at Level 1 returns only high-level architecture types
    lvl1 = await client.get(
        f"/api/v1/graph/overview?workspace_id={ws_a}&abstraction_level=1",
        headers=headers_a,
    )
    assert lvl1.status_code == 200
    lvl1_types = {n["entity_type"] for n in lvl1.json()["nodes"]}
    assert lvl1_types <= {t.value for t in ABSTRACTION_LEVEL_TYPES[1]}
    assert lvl1.json()["is_demo_dataset"] is True

    # 6. Paginated nodes & filtering
    nodes_res = await client.get(
        f"/api/v1/graph/nodes?workspace_id={ws_a}&entity_type=TABLE&offset=0&limit=1",
        headers=headers_a,
    )
    assert nodes_res.status_code == 200
    assert nodes_res.json()["total"] == 2
    assert len(nodes_res.json()["items"]) == 1

    # 7. Node detail inspection
    detail = await client.get(
        f"/api/v1/graph/nodes/tbl-customer?workspace_id={ws_a}",
        headers=headers_a,
    )
    assert detail.status_code == 200
    assert detail.json()["node"]["name"] == "CUSTOMER_TABLE"
    assert detail.json()["connected_count"] >= 4

    # 8. Semantic upstream vs downstream traversal on CUSTOMER_TABLE
    deps = await client.get(
        f"/api/v1/graph/nodes/tbl-customer/dependencies?workspace_id={ws_a}&depth=1",
        headers=headers_a,
    )
    assert deps.status_code == 200
    dep_ids = {n["id"] for n in deps.json()["nodes"]}
    # CUSTOMER_SERVICE writes to CUSTOMER_TABLE; ENTERPRISE_CORE_DB contains it -> upstream!
    assert "svc-customer" in dep_ids
    assert "db-enterprise" in dep_ids
    # ORDER_SERVICE reads from CUSTOMER_TABLE -> downstream, NOT upstream!
    assert "svc-order" not in dep_ids

    dependents = await client.get(
        f"/api/v1/graph/nodes/tbl-customer/dependents?workspace_id={ws_a}&depth=3",
        headers=headers_a,
    )
    assert dependents.status_code == 200
    dependent_ids = {n["id"] for n in dependents.json()["nodes"]}
    assert "svc-order" in dependent_ids
    assert "prg-payment" in dependent_ids
    assert "rpt-settlement" in dependent_ids

    # 9. Search entities
    search_res = await client.get(
        f"/api/v1/graph/search?workspace_id={ws_a}&q=CREDIT",
        headers=headers_a,
    )
    assert search_res.status_code == 200
    found_ids = {n["id"] for n in search_res.json()["items"]}
    assert "fn-credit-eval" in found_ids
    assert "rule-credit-04" in found_ids

    # 10. Expand node prevents duplicate nodes already on canvas
    expand_res = await client.post(
        "/api/v1/graph/expand",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "node_id": "svc-order",
            "depth": 1,
            "existing_node_ids": ["svc-order", "tbl-customer"],
            "limit": 50,
        },
    )
    assert expand_res.status_code == 200
    expanded_ids = {n["id"] for n in expand_res.json()["nodes"]}
    assert "svc-order" not in expanded_ids
    assert "tbl-customer" not in expanded_ids
    assert "prg-payment" in expanded_ids

    # 11. Relationships pagination & Subgraph filtering
    rels_res = await client.get(
        f"/api/v1/graph/relationships?workspace_id={ws_a}&relationship_type=READS_FROM",
        headers=headers_a,
    )
    assert rels_res.status_code == 200
    assert rels_res.json()["total"] == 2

    subgraph_res = await client.post(
        "/api/v1/graph/subgraph",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "module": "ORDER MODULE",
            "entity_types": [EntityType.SERVICE.value, EntityType.PROGRAM.value],
            "relationship_types": [RelationshipType.TRIGGERS.value],
        },
    )
    assert subgraph_res.status_code == 200
    assert {n["id"] for n in subgraph_res.json()["nodes"]} == {"svc-order", "prg-payment"}
    assert len(subgraph_res.json()["edges"]) == 1

    # 12. Statistics endpoint
    stats_res = await client.get(
        f"/api/v1/graph/statistics?workspace_id={ws_a}", headers=headers_a
    )
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_nodes"] == 16
    assert stats["total_relationships"] == 23
    assert "CUSTOMER MANAGEMENT APPLICATION" in stats["applications"]
