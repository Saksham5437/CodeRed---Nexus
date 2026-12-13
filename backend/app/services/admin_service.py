import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.user import User
from app.models.workspace import WorkspaceActivity
from app.schemas.auth import UserRole


class AdminService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_users(self, offset: int, limit: int) -> tuple[list[User], int]:
        users = list(self.db.scalars(select(User).order_by(User.created_at.desc()).offset(offset).limit(limit)))
        total = int(self.db.scalar(select(func.count()).select_from(User)) or 0)
        return users, total

    def update_user_status(self, user_id: uuid.UUID, is_active: bool, current_user: User) -> User:
        user = self.db.get(User, user_id)
        if user is None:
            raise NotFoundError("User not found.")
        if user.id == current_user.id and not is_active:
            raise BadRequestError("Administrators cannot deactivate their own account.")
        user.is_active = is_active
        self.db.flush()
        return user

    def audit_logs(self, offset: int, limit: int) -> tuple[list[WorkspaceActivity], int]:
        items = list(self.db.scalars(select(WorkspaceActivity).order_by(WorkspaceActivity.created_at.desc()).offset(offset).limit(limit)))
        total = int(self.db.scalar(select(func.count()).select_from(WorkspaceActivity)) or 0)
        return items, total
