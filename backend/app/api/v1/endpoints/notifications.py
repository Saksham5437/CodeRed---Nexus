import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.workspace_repository import NotificationRepository
from app.schemas.auth import UserRole
from app.schemas.notification import NotificationListResponse, NotificationOut
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])


def get_notification_service(
    db: Session = Depends(get_db_session),
) -> NotificationService:
    return NotificationService(NotificationRepository(db))


@router.get("", response_model=NotificationListResponse)
def list_notifications(
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: NotificationService = Depends(get_notification_service),
) -> NotificationListResponse:
    return service.list_notifications(current_user)


@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: NotificationService = Depends(get_notification_service),
) -> NotificationOut:
    result = service.mark_read(notification_id, current_user)
    db.commit()
    return result


@router.post("/read-all", status_code=status.HTTP_204_NO_CONTENT)
def mark_all_notifications_read(
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: NotificationService = Depends(get_notification_service),
) -> None:
    service.mark_all_read(current_user)
    db.commit()


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
def dismiss_notification(
    notification_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: NotificationService = Depends(get_notification_service),
) -> None:
    service.dismiss(notification_id, current_user)
    db.commit()
