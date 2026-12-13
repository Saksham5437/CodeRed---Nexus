from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config.settings import Settings, get_settings
from app.core.redis import RedisManager
from app.dependencies.container import (
    get_db_session,
    get_neo4j_client,
    get_redis_manager,
)
from app.graph.client import Neo4jClient
from app.graph.connection import Neo4jConnectionManager
from app.graph.models import EntityType, RelationshipType
from app.graph.repository import GraphRepository
from app.graph.schemas import (
    GraphExpandRequest,
    GraphNodeDetailResponse,
    GraphNodeListResponse,
    GraphOverviewResponse,
    GraphRelationshipListResponse,
    GraphSearchResponse,
    GraphStatisticsResponse,
    GraphSubgraphRequest,
    GraphSubgraphResponse,
    GraphTraversalResponse,
    SeedDemoGraphRequest,
    SeedDemoGraphResponse,
    TraversalDirection,
)
from app.graph.service import GraphService
from app.models.user import User
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository
from app.schemas.auth import UserRole

router = APIRouter(prefix="/graph", tags=["Knowledge Graph"])


def get_graph_service(
    db: Session = Depends(get_db_session),
    neo4j: Neo4jClient = Depends(get_neo4j_client),
    redis: RedisManager = Depends(get_redis_manager),
    settings: Settings = Depends(get_settings),
) -> GraphService:
    conn = Neo4jConnectionManager(neo4j, settings)
    return GraphService(
        graph_repo=GraphRepository(conn),
        workspace_repo=WorkspaceRepository(db),
        activity_repo=ActivityRepository(db),
        redis_manager=redis,
    )


@router.get("/overview", response_model=GraphOverviewResponse)
async def get_graph_overview(
    workspace_id: str = Query(min_length=1, max_length=64),
    abstraction_level: int = Query(default=2, ge=1, le=5),
    limit: int = Query(default=80, ge=1, le=200),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphOverviewResponse:
    return await service.get_overview(
        workspace_id=workspace_id,
        current_user=current_user,
        abstraction_level=abstraction_level,
        limit=limit,
    )


@router.get("/nodes", response_model=GraphNodeListResponse)
async def list_graph_nodes(
    workspace_id: str = Query(min_length=1, max_length=64),
    entity_type: list[EntityType] | None = Query(default=None),
    abstraction_level: int | None = Query(default=None, ge=1, le=5),
    application: str | None = Query(default=None, max_length=120),
    module: str | None = Query(default=None, max_length=120),
    database_name: str | None = Query(default=None, max_length=120),
    search: str | None = Query(default=None, max_length=120),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=150),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphNodeListResponse:
    return await service.list_nodes(
        workspace_id=workspace_id,
        current_user=current_user,
        entity_types=entity_type,
        abstraction_level=abstraction_level,
        application=application,
        module=module,
        database_name=database_name,
        search=search,
        offset=offset,
        limit=limit,
    )


@router.get("/nodes/{node_id}", response_model=GraphNodeDetailResponse)
async def get_graph_node_detail(
    node_id: str,
    workspace_id: str = Query(min_length=1, max_length=64),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphNodeDetailResponse:
    return await service.get_node_detail(
        workspace_id=workspace_id,
        node_id=node_id,
        current_user=current_user,
    )


@router.get("/nodes/{node_id}/neighbors", response_model=GraphTraversalResponse)
async def get_graph_node_neighbors(
    node_id: str,
    workspace_id: str = Query(min_length=1, max_length=64),
    direction: TraversalDirection = Query(default="all"),
    limit: int = Query(default=50, ge=1, le=150),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphTraversalResponse:
    return await service.get_neighbors(
        workspace_id=workspace_id,
        node_id=node_id,
        current_user=current_user,
        direction=direction,
        limit=limit,
    )


@router.get("/nodes/{node_id}/dependencies", response_model=GraphTraversalResponse)
async def get_graph_node_dependencies(
    node_id: str,
    workspace_id: str = Query(min_length=1, max_length=64),
    depth: int = Query(default=2, ge=1, le=5),
    limit: int = Query(default=100, ge=1, le=200),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphTraversalResponse:
    """Traverse upstream dependencies that feed or influence the target entity."""
    return await service.traverse_dependencies(
        workspace_id=workspace_id,
        node_id=node_id,
        current_user=current_user,
        direction="upstream",
        depth=depth,
        limit=limit,
    )


@router.get("/nodes/{node_id}/dependents", response_model=GraphTraversalResponse)
async def get_graph_node_dependents(
    node_id: str,
    workspace_id: str = Query(min_length=1, max_length=64),
    depth: int = Query(default=2, ge=1, le=5),
    limit: int = Query(default=100, ge=1, le=200),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphTraversalResponse:
    """Traverse downstream dependents that consume or rely on the target entity."""
    return await service.traverse_dependencies(
        workspace_id=workspace_id,
        node_id=node_id,
        current_user=current_user,
        direction="downstream",
        depth=depth,
        limit=limit,
    )


@router.get("/relationships", response_model=GraphRelationshipListResponse)
async def list_graph_relationships(
    workspace_id: str = Query(min_length=1, max_length=64),
    relationship_type: list[RelationshipType] | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphRelationshipListResponse:
    return await service.list_relationships(
        workspace_id=workspace_id,
        current_user=current_user,
        relationship_types=relationship_type,
        offset=offset,
        limit=limit,
    )


@router.get("/search", response_model=GraphSearchResponse)
async def search_graph_entities(
    workspace_id: str = Query(min_length=1, max_length=64),
    q: str = Query(default="", max_length=120),
    entity_type: list[EntityType] | None = Query(default=None),
    limit: int = Query(default=25, ge=1, le=100),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: GraphService = Depends(get_graph_service),
) -> GraphSearchResponse:
    result = await service.search_entities(
        workspace_id=workspace_id,
        query=q,
        current_user=current_user,
        entity_types=entity_type,
        limit=limit,
    )
    db.commit()
    return result


@router.post("/expand", response_model=GraphSubgraphResponse)
async def expand_graph_node(
    payload: GraphExpandRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: GraphService = Depends(get_graph_service),
) -> GraphSubgraphResponse:
    result = await service.expand_node(payload, current_user)
    db.commit()
    return result


@router.post("/subgraph", response_model=GraphSubgraphResponse)
async def query_graph_subgraph(
    payload: GraphSubgraphRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphSubgraphResponse:
    return await service.get_subgraph(payload, current_user)


@router.get("/statistics", response_model=GraphStatisticsResponse)
async def get_graph_statistics(
    workspace_id: str = Query(min_length=1, max_length=64),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: GraphService = Depends(get_graph_service),
) -> GraphStatisticsResponse:
    return await service.get_statistics(
        workspace_id=workspace_id,
        current_user=current_user,
    )


@router.post("/demo-seed", response_model=SeedDemoGraphResponse)
async def seed_demo_graph(
    payload: SeedDemoGraphRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: GraphService = Depends(get_graph_service),
) -> SeedDemoGraphResponse:
    """Explicitly load the labelled demonstration graph into the authorized workspace."""
    result = await service.seed_demo_graph(
        workspace_id=payload.workspace_id,
        current_user=current_user,
    )
    db.commit()
    return result
