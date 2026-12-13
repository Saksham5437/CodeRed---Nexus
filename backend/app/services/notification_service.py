import uuid

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User, utc_now
from app.repositories.workspace_repository import NotificationRepository
from app.schemas.notification import NotificationListResponse, NotificationOut
from app.services.base import BaseService


class NotificationService(BaseService):
    """Manages user in-app notifications."""

    def __init__(self, notification_repo: NotificationRepository) -> None:
        self._repo = notification_repo

    def list_notifications(self, current_user: User) -> NotificationListResponse:
        items = self._repo.list_active_for_user(current_user.id)
        unread_count = sum(1 for item in items if not item.is_read)
        return NotificationListResponse(
            items=[NotificationOut.model_validate(item) for item in items],
            unread_count=unread_count,
        )

    def mark_read(
        self, notification_id: uuid.UUID, current_user: User
    ) -> NotificationOut:
        record = self._repo.get_by_id(notification_id)
        if record is None or record.dismissed_at is not None:
            raise NotFoundError("Notification not found.")
        if record.user_id != current_user.id:
            raise ForbiddenError("You cannot modify another user's notification.")
        record.is_read = True
        return NotificationOut.model_validate(record)

    def mark_all_read(self, current_user: User) -> None:
        self._repo.mark_all_read(current_user.id)

    def dismiss(self, notification_id: uuid.UUID, current_user: User) -> None:
        record = self._repo.get_by_id(notification_id)
        if record is None or record.dismissed_at is not None:
            raise NotFoundError("Notification not found.")
        if record.user_id != current_user.id:
            raise ForbiddenError("You cannot dismiss another user's notification.")
        record.dismissed_at = utc_now()
