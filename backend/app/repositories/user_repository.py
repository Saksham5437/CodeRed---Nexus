import uuid
from datetime import datetime

from sqlalchemy import select, update

from app.models.user import EmailVerification, PasswordReset, Session, User, utc_now
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """MySQL data access for User records."""

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        result = self.session.execute(select(User).where(User.email == normalized))
        return result.scalar_one_or_none()

    def create(
        self,
        *,
        full_name: str,
        email: str,
        password_hash: str,
        role: str = "user",
        is_verified: bool = False,
    ) -> User:
        user = User(
            full_name=full_name,
            email=email.strip().lower(),
            password_hash=password_hash,
            role=role,
            is_active=True,
            is_verified=is_verified,
        )
        self.session.add(user)
        self.session.flush()
        self.session.refresh(user)
        return user

    def update_last_login(self, user: User, timestamp: datetime) -> None:
        user.last_login_at = timestamp
        self.session.flush()

    def mark_verified(self, user: User) -> None:
        user.is_verified = True
        self.session.flush()

    def update_password(self, user: User, password_hash: str) -> None:
        user.password_hash = password_hash
        self.session.flush()


class SessionRepository(BaseRepository[Session]):
    """MySQL data access for rotating refresh sessions."""

    def create(
        self,
        *,
        user_id: uuid.UUID,
        refresh_token_hash: str,
        expires_at: datetime,
    ) -> Session:
        record = Session(
            user_id=user_id,
            refresh_token_hash=refresh_token_hash,
            expires_at=expires_at,
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_token_hash(self, token_hash: str) -> Session | None:
        result = self.session.execute(
            select(Session).where(Session.refresh_token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    def revoke_session(self, record: Session, revoked_at: datetime) -> None:
        record.revoked_at = revoked_at
        self.session.flush()

    def revoke_all_for_user(self, user_id: uuid.UUID, revoked_at: datetime) -> None:
        self.session.execute(
            update(Session)
            .where(Session.user_id == user_id, Session.revoked_at.is_(None))
            .values(revoked_at=revoked_at)
        )
        self.session.flush()


class EmailVerificationRepository(BaseRepository[EmailVerification]):
    """MySQL data access for email verification tokens."""

    def invalidate_pending_for_user(self, user_id: uuid.UUID) -> None:
        self.session.execute(
            update(EmailVerification)
            .where(
                EmailVerification.user_id == user_id,
                EmailVerification.used_at.is_(None),
            )
            .values(used_at=utc_now())
        )
        self.session.flush()

    def create(
        self,
        *,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> EmailVerification:
        record = EmailVerification(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_token_hash(self, token_hash: str) -> EmailVerification | None:
        result = self.session.execute(
            select(EmailVerification).where(EmailVerification.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    def mark_used(self, record: EmailVerification, used_at: datetime) -> None:
        record.used_at = used_at
        self.session.flush()


class PasswordResetRepository(BaseRepository[PasswordReset]):
    """MySQL data access for password reset tokens."""

    def invalidate_pending_for_user(self, user_id: uuid.UUID) -> None:
        self.session.execute(
            update(PasswordReset)
            .where(
                PasswordReset.user_id == user_id,
                PasswordReset.used_at.is_(None),
            )
            .values(used_at=utc_now())
        )
        self.session.flush()

    def create(
        self,
        *,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> PasswordReset:
        record = PasswordReset(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_token_hash(self, token_hash: str) -> PasswordReset | None:
        result = self.session.execute(
            select(PasswordReset).where(PasswordReset.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    def mark_used(self, record: PasswordReset, used_at: datetime) -> None:
        record.used_at = used_at
        self.session.flush()
