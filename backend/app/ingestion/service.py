import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import PurePath

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.mysql import MySQLManager
from app.core.redis import RedisManager
from app.graph.repository import GraphRepository
from app.ingestion.adapters import parse_source
from app.ingestion.schemas import IngestionJobDetailDto, IngestionJobDto, IngestionListDto
from app.ingestion.validation import validate_source
from app.models.ingestion import IngestionApproval, IngestionError, IngestionJob, IngestionSource, IngestionVersion
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import WorkspaceRepository

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {"csv", "json", "sql", "ddl"}


class IngestionService:
    def __init__(self, *, db: Session, mysql: MySQLManager, graph: GraphRepository, redis: RedisManager | None = None) -> None:
        self.db = db
        self.mysql = mysql
        self.graph = graph
        self.redis = redis

    def workspace(self, workspace_id: str, user: User) -> Workspace:
        try:
            parsed = uuid.UUID(workspace_id)
        except ValueError as exc:
            raise NotFoundError("Workspace not found.") from exc
        item = WorkspaceRepository(self.db).get_by_id(parsed)
        if item is None or item.is_archived:
            raise NotFoundError("Workspace not found.")
        if item.owner_id != user.id:
            raise ForbiddenError("You do not have permission to ingest data into this workspace.")
        return item

    def create_job(self, *, workspace_id: str, user: User, filename: str, content_type: str, content: bytes) -> IngestionJob:
        self.workspace(workspace_id, user)
        safe_name = PurePath(filename or "upload").name
        extension = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
        if extension not in ALLOWED_EXTENSIONS:
            raise BadRequestError("Unsupported format. Upload CSV, JSON, or SQL DDL.")
        if len(content) == 0 or len(content) > MAX_UPLOAD_BYTES:
            raise BadRequestError("Upload must be between 1 byte and 10 MB.")
        job = IngestionJob(user_id=user.id, workspace_id=uuid.UUID(workspace_id), source_name=safe_name, source_format=extension, status="QUEUED", stage="queued")
        self.db.add(job)
        self.db.flush()
        self.db.add(IngestionSource(job_id=job.id, original_filename=safe_name, content_type=content_type or "application/octet-stream", size_bytes=len(content), sha256=hashlib.sha256(content).hexdigest()))
        self.db.commit()
        return job

    async def process_job(self, *, job_id: uuid.UUID, content: bytes, settings_graph: GraphRepository) -> None:
        # The task receives bytes only for the bounded upload lifetime; no uploaded path is ever executed.
        with self.mysql.session_scope() as session:
            job = session.get(IngestionJob, job_id)
            if job is None:
                return
            try:
                job.status, job.stage, job.progress = "PARSING", "parsing", 20
                session.flush()
                await self._progress(job_id, "parsing", 20)
                parsed = parse_source(content, job.source_format)
                job.entity_count, job.relationship_count = len(parsed.entities), len(parsed.relationships)
                job.status, job.stage, job.progress = "VALIDATING", "validation", 55
                await self._progress(job_id, "validation", 55)
                existing_ids = await settings_graph.get_workspace_entity_ids(workspace_id=str(job.workspace_id))
                entities, relationships = validate_source(parsed, existing_ids)
                job.entities, job.relationships = entities, relationships
                job.error_count = sum(bool(item["errors"]) for item in entities + relationships)
                job.duplicate_count = sum(item["status"] == "duplicate" for item in entities + relationships)
                job.progress = 100
                job.status = "READY_FOR_REVIEW" if job.error_count == 0 else "FAILED"
                job.stage = "review" if job.error_count == 0 else "validation_failed"
                await self._progress(job_id, job.stage, 100)
                job.error_message = None if job.error_count == 0 else "Validation errors must be corrected before publishing."
                if job.error_count:
                    session.add(IngestionError(job_id=job.id, stage="validation", message=job.error_message or "Validation failed"))
                job.completed_at = datetime.now(timezone.utc)
            except Exception as exc:
                job.status, job.stage, job.progress, job.error_message = "FAILED", "failed", 100, str(exc)[:2000]
                job.completed_at = datetime.now(timezone.utc)
                session.add(IngestionError(job_id=job.id, stage=job.stage, message=job.error_message))

    async def _progress(self, job_id: uuid.UUID, stage: str, progress: int) -> None:
        if self.redis is None or not self.redis.is_configured:
            return
        try:
            await self.redis.client.hset(f"ingestion:{job_id}", mapping={"stage": stage, "progress": progress})
            await self.redis.client.expire(f"ingestion:{job_id}", 86400)
        except Exception:
            return

    def get_job(self, *, job_id: str, user: User) -> IngestionJob:
        try:
            parsed = uuid.UUID(job_id)
        except ValueError as exc:
            raise NotFoundError("Ingestion job not found.") from exc
        job = self.db.get(IngestionJob, parsed)
        if job is None or job.user_id != user.id:
            raise NotFoundError("Ingestion job not found.")
        self.workspace(str(job.workspace_id), user)
        return job

    def list_jobs(self, *, workspace_id: str, user: User, offset: int, limit: int) -> IngestionListDto:
        self.workspace(workspace_id, user)
        ws_id = uuid.UUID(workspace_id)
        query = select(IngestionJob).where(IngestionJob.user_id == user.id, IngestionJob.workspace_id == ws_id).order_by(IngestionJob.created_at.desc()).offset(offset).limit(limit)
        items = list(self.db.scalars(query))
        total = int(self.db.scalar(select(func.count()).select_from(IngestionJob).where(IngestionJob.user_id == user.id, IngestionJob.workspace_id == ws_id)) or 0)
        return IngestionListDto(workspace_id=workspace_id, items=[self.to_dto(item) for item in items], total=total, offset=offset, limit=limit)

    def approve(self, *, job_id: str, user: User, approve: bool, comment: str) -> IngestionJob:
        job = self.get_job(job_id=job_id, user=user)
        if job.status != "READY_FOR_REVIEW":
            raise BadRequestError("Only jobs with no validation errors can be approved.")
        self.db.add(IngestionApproval(job_id=job.id, user_id=user.id, approved=approve, comment=comment))
        if not approve:
            job.status, job.stage = "REJECTED", "rejected"
            self.db.commit()
            return job
        version = int(self.db.scalar(select(func.max(IngestionVersion.version_number)).where(IngestionVersion.workspace_id == job.workspace_id)) or 0) + 1
        entity_count, relationship_count = self._publish_sync(job, version)
        job.status, job.stage, job.progress = "PUBLISHED", "published", 100
        self.db.add(IngestionVersion(job_id=job.id, workspace_id=job.workspace_id, version_number=version, published_entities=entity_count, published_relationships=relationship_count))
        self.db.commit()
        return job

    def _publish_sync(self, job: IngestionJob, version: int) -> tuple[int, int]:
        import asyncio
        entities = [item for item in job.entities if item["status"] in {"valid", "duplicate"}]
        relationships = [item for item in job.relationships if item["status"] == "valid"]
        return asyncio.run(self.graph.publish_ingestion(workspace_id=str(job.workspace_id), source_name=job.source_name, version=version, entities=entities, relationships=relationships))

    @staticmethod
    def to_dto(job: IngestionJob) -> IngestionJobDto:
        return IngestionJobDto(id=str(job.id), workspace_id=str(job.workspace_id), source_name=job.source_name, source_format=job.source_format, status=job.status, stage=job.stage, progress=job.progress, entity_count=job.entity_count, relationship_count=job.relationship_count, valid_entity_count=sum(item.get("status") in {"valid", "duplicate"} for item in job.entities), valid_relationship_count=sum(item.get("status") == "valid" for item in job.relationships), error_count=job.error_count, duplicate_count=job.duplicate_count, error_message=job.error_message, created_at=job.created_at, completed_at=job.completed_at)

    def detail_dto(self, job: IngestionJob) -> IngestionJobDetailDto:
        return IngestionJobDetailDto(**self.to_dto(job).model_dump(), entities=job.entities, relationships=job.relationships)

