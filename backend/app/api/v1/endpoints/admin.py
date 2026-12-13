import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.dependencies.container import get_db_session, get_health_service
from app.models.user import User
from app.services.admin_service import AdminService
from app.schemas.auth import UserRole
from app.schemas.health import HealthResponse
from app.services.health_service import HealthService

router = APIRouter(prefix="/admin", tags=["Administration"])


class AdminUserDto(BaseModel):
    id: str
    full_name: str
    email: str
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: str
    last_login_at: str | None


class AdminUserListDto(BaseModel):
    items: list[AdminUserDto]
    total: int
    offset: int
    limit: int


class AdminUserStatusRequest(BaseModel):
    is_active: bool = Field(description="Whether the account may authenticate")


class AdminActivityDto(BaseModel):
    id: str
    user_id: str
    workspace_id: str | None
    activity_type: str
    summary: str
    target_path: str | None
    created_at: str


class AdminActivityListDto(BaseModel):
    items: list[AdminActivityDto]
    total: int
    offset: int
    limit: int


def _user_dto(user: User) -> AdminUserDto:
    return AdminUserDto(id=str(user.id), full_name=user.full_name, email=user.email, role=UserRole(user.role), is_active=user.is_active, is_verified=user.is_verified, created_at=user.created_at.isoformat(), last_login_at=user.last_login_at.isoformat() if user.last_login_at else None)


def get_admin_service(db: Session = Depends(get_db_session)) -> AdminService:
    return AdminService(db)


@router.get("/users", response_model=AdminUserListDto)
def list_users(offset: int = Query(0, ge=0), limit: int = Query(25, ge=1, le=100), _current_user: User = Depends(require_roles(UserRole.ADMIN)), service: AdminService = Depends(get_admin_service)) -> AdminUserListDto:
    users, total = service.list_users(offset, limit)
    return AdminUserListDto(items=[_user_dto(user) for user in users], total=total, offset=offset, limit=limit)


@router.patch("/users/{user_id}/status", response_model=AdminUserDto)
def update_user_status(user_id: uuid.UUID, payload: AdminUserStatusRequest, current_user: User = Depends(require_roles(UserRole.ADMIN)), db: Session = Depends(get_db_session), service: AdminService = Depends(get_admin_service)) -> AdminUserDto:
    user = service.update_user_status(uuid.UUID(user_id), payload.is_active, current_user)
    db.commit()
    return _user_dto(user)


@router.get("/monitoring", response_model=HealthResponse)
async def monitoring(_current_user: User = Depends(require_roles(UserRole.ADMIN)), health_service: HealthService = Depends(get_health_service)) -> HealthResponse:
    return await health_service.get_health()


@router.get("/audit-logs", response_model=AdminActivityListDto)
def audit_logs(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), _current_user: User = Depends(require_roles(UserRole.ADMIN)), service: AdminService = Depends(get_admin_service)) -> AdminActivityListDto:
    entries, total = service.audit_logs(offset, limit)
    items = [AdminActivityDto(id=str(item.id), user_id=str(item.user_id), workspace_id=str(item.workspace_id) if item.workspace_id else None, activity_type=item.activity_type, summary=item.summary, target_path=item.target_path, created_at=item.created_at.isoformat()) for item in entries]
    return AdminActivityListDto(items=items, total=total, offset=offset, limit=limit)

