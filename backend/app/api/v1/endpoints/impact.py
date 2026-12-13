from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session, get_neo4j_client
from app.graph.client import Neo4jClient
from app.graph.connection import Neo4jConnectionManager
from app.graph.repository import GraphRepository
from app.impact_analysis.repository import ImpactAnalysisRepository
from app.impact_analysis.schemas import (
    EntityPreviewResponse, ImpactAnalysisListResponse, ImpactAnalysisResponse,
    ImpactAnalyzeRequest, ImpactPathResponse,
)
from app.impact_analysis.service import ImpactAnalysisService
from app.models.user import User
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.auth import UserRole

router = APIRouter(prefix="/impact", tags=["Impact Analysis"])


def get_service(db: Session = Depends(get_db_session), neo4j: Neo4jClient = Depends(get_neo4j_client),
                settings: Settings = Depends(get_settings)) -> ImpactAnalysisService:
    return ImpactAnalysisService(graph_repo=GraphRepository(Neo4jConnectionManager(neo4j, settings)),
        workspace_repo=WorkspaceRepository(db), analysis_repo=ImpactAnalysisRepository(db))


@router.post("/analyze", response_model=ImpactAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze(payload: ImpactAnalyzeRequest, db: Session = Depends(get_db_session),
                  current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
                  service: ImpactAnalysisService = Depends(get_service)) -> ImpactAnalysisResponse:
    result = await service.analyze(payload=payload, user=current_user)
    db.commit()
    return result


@router.get("/analyses", response_model=ImpactAnalysisListResponse)
def list_analyses(workspace_id: str = Query(..., min_length=1, max_length=64), offset: int = Query(0, ge=0),
                  limit: int = Query(25, ge=1, le=50), current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
                  service: ImpactAnalysisService = Depends(get_service)) -> ImpactAnalysisListResponse:
    return service.list_analyses(workspace_id=workspace_id, user=current_user, offset=offset, limit=limit)


@router.get("/analyses/{analysis_id}", response_model=ImpactAnalysisResponse)
def get_analysis(analysis_id: str, current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
                 service: ImpactAnalysisService = Depends(get_service)) -> ImpactAnalysisResponse:
    return service.get_analysis(analysis_id=analysis_id, user=current_user)


@router.delete("/analyses/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(analysis_id: str, db: Session = Depends(get_db_session), current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
                    service: ImpactAnalysisService = Depends(get_service)) -> None:
    service.delete_analysis(analysis_id=analysis_id, user=current_user)
    db.commit()


@router.get("/entities/{entity_id}/preview", response_model=EntityPreviewResponse)
async def preview(entity_id: str, workspace_id: str = Query(..., min_length=1, max_length=64),
                  current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
                  service: ImpactAnalysisService = Depends(get_service)) -> EntityPreviewResponse:
    return await service.preview(workspace_id=workspace_id, entity_id=entity_id, user=current_user)


@router.get("/analyses/{analysis_id}/paths", response_model=ImpactPathResponse)
def get_paths(analysis_id: str, current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
              service: ImpactAnalysisService = Depends(get_service)) -> ImpactPathResponse:
    return service.paths(analysis_id=analysis_id, user=current_user)

