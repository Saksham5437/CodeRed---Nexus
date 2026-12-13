from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.ai.repositories.conversation_repository import ConversationRepository
from app.ai.schemas.request import (
    AssistantQueryRequest,
    CreateConversationRequest,
    RenameConversationRequest,
)
from app.ai.schemas.response import (
    AssistantHealthResponse,
    AssistantQueryResponse,
    AssistantSuggestionsResponse,
    ConversationDetailDto,
    ConversationListDto,
    ConversationSummaryDto,
)
from app.ai.services.assistant_service import AssistantService
from app.auth.dependencies import rate_limit, require_roles
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session, get_neo4j_client
from app.graph.client import Neo4jClient
from app.graph.connection import Neo4jConnectionManager
from app.graph.repository import GraphRepository
from app.models.user import User
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository
from app.schemas.auth import UserRole

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


def get_assistant_service(
    db: Session = Depends(get_db_session),
    neo4j: Neo4jClient = Depends(get_neo4j_client),
    settings: Settings = Depends(get_settings),
) -> AssistantService:
    conn = Neo4jConnectionManager(neo4j, settings)
    return AssistantService(
        settings=settings,
        workspace_repo=WorkspaceRepository(db),
        activity_repo=ActivityRepository(db),
        conversation_repo=ConversationRepository(db),
        graph_repo=GraphRepository(conn),
    )


@router.get(
    "/health",
    response_model=AssistantHealthResponse,
    summary="Check AI LLM provider configuration status",
)
def get_assistant_health(
    _current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> AssistantHealthResponse:
    return service.get_health()


@router.get(
    "/suggestions",
    response_model=AssistantSuggestionsResponse,
    summary="Retrieve graph-derived workspace question suggestions",
)
async def get_assistant_suggestions(
    workspace_id: str = Query(..., min_length=1, max_length=64),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> AssistantSuggestionsResponse:
    return await service.get_suggestions(
        workspace_id=workspace_id,
        current_user=current_user,
    )


@router.post(
    "/query",
    response_model=AssistantQueryResponse,
    dependencies=[Depends(rate_limit("ai_query", "AI_RATE_LIMIT_PER_MINUTE"))],
    summary="Execute natural-language enterprise dependency analysis grounded in Neo4j",
)
async def query_assistant(
    payload: AssistantQueryRequest,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> AssistantQueryResponse:
    response = await service.process_query(
        payload=payload,
        current_user=current_user,
    )
    db.commit()
    return response


@router.post(
    "/conversations",
    response_model=ConversationSummaryDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new workspace-scoped AI assistant conversation",
)
def create_conversation(
    payload: CreateConversationRequest,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> ConversationSummaryDto:
    convo = service.create_conversation(
        workspace_id=payload.workspace_id,
        title=payload.title,
        current_user=current_user,
    )
    db.commit()
    return convo


@router.get(
    "/conversations",
    response_model=ConversationListDto,
    summary="List conversations for the active user and workspace",
)
def list_conversations(
    workspace_id: str = Query(..., min_length=1, max_length=64),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=25, ge=1, le=50),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> ConversationListDto:
    return service.list_conversations(
        workspace_id=workspace_id,
        current_user=current_user,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailDto,
    summary="Retrieve full message history for a conversation",
)
def get_conversation(
    conversation_id: str,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> ConversationDetailDto:
    return service.get_conversation(
        conversation_id=conversation_id,
        current_user=current_user,
    )


@router.patch(
    "/conversations/{conversation_id}",
    response_model=ConversationSummaryDto,
    summary="Rename an existing AI conversation",
)
def rename_conversation(
    conversation_id: str,
    payload: RenameConversationRequest,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> ConversationSummaryDto:
    updated = service.rename_conversation(
        conversation_id=conversation_id,
        title=payload.title,
        current_user=current_user,
    )
    db.commit()
    return updated


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an AI conversation",
)
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db_session),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: AssistantService = Depends(get_assistant_service),
) -> None:
    service.delete_conversation(
        conversation_id=conversation_id,
        current_user=current_user,
    )
    db.commit()
