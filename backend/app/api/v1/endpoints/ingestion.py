from fastapi import APIRouter, BackgroundTasks, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config.settings import Settings, get_settings
from app.core.mysql import MySQLManager
from app.core.redis import RedisManager
from app.dependencies.container import get_db_session, get_mysql_manager, get_neo4j_client, get_redis_manager
from app.graph.client import Neo4jClient
from app.graph.connection import Neo4jConnectionManager
from app.graph.repository import GraphRepository
from app.ingestion.schemas import IngestionApprovalRequest, IngestionJobDetailDto, IngestionJobDto, IngestionListDto
from app.ingestion.service import IngestionService
from app.models.user import User
from app.schemas.auth import UserRole

router = APIRouter(prefix="/ingestion", tags=["Enterprise Ingestion"])


def get_service(db: Session = Depends(get_db_session), mysql: MySQLManager = Depends(get_mysql_manager), neo4j: Neo4jClient = Depends(get_neo4j_client), settings: Settings = Depends(get_settings), redis: RedisManager = Depends(get_redis_manager)) -> IngestionService:
    return IngestionService(db=db, mysql=mysql, graph=GraphRepository(Neo4jConnectionManager(neo4j, settings)), redis=redis)


@router.post("/jobs", response_model=IngestionJobDto, status_code=status.HTTP_202_ACCEPTED)
async def submit_job(background_tasks: BackgroundTasks, workspace_id: str = Query(..., min_length=1, max_length=64), file: UploadFile = File(...), current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)), service: IngestionService = Depends(get_service)) -> IngestionJobDto:
    content = await file.read()
    job = service.create_job(workspace_id=workspace_id, user=current_user, filename=file.filename or "upload", content_type=file.content_type or "application/octet-stream", content=content)
    background_tasks.add_task(service.process_job, job_id=job.id, content=content, settings_graph=service.graph)
    return service.to_dto(job)


@router.get("/jobs", response_model=IngestionListDto)
def list_jobs(workspace_id: str = Query(..., min_length=1, max_length=64), offset: int = Query(0, ge=0), limit: int = Query(25, ge=1, le=100), current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)), service: IngestionService = Depends(get_service)) -> IngestionListDto:
    return service.list_jobs(workspace_id=workspace_id, user=current_user, offset=offset, limit=limit)


@router.get("/jobs/{job_id}", response_model=IngestionJobDetailDto)
def get_job(job_id: str, current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)), service: IngestionService = Depends(get_service)) -> IngestionJobDetailDto:
    return service.detail_dto(service.get_job(job_id=job_id, user=current_user))


@router.post("/jobs/{job_id}/approval", response_model=IngestionJobDto)
async def approve_job(job_id: str, payload: IngestionApprovalRequest, db: Session = Depends(get_db_session), current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)), service: IngestionService = Depends(get_service)) -> IngestionJobDto:
    result = await service.approve(job_id=job_id, user=current_user, approve=payload.approve, comment=payload.comment)
    db.commit()
    return service.to_dto(result)

