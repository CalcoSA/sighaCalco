from app.application.interfaces.ISessionApplication import ISessionApplication
from app.domain.interfaces.ISessionRepository import ISessionRepository
from datetime import datetime, timedelta, timezone
from app.infrastructure.db.config import settings
from app.domain.entities.session import Session
from uuid import uuid4

class SessionApplication(ISessionApplication):

    def __init__(self, sessionRepository: ISessionRepository):
        self.sessionRepository = sessionRepository

    def _utcNow(self) -> datetime:
        return datetime.now(timezone.utc).replace(tzinfo=None)

    def create(self, IdUser: int, expiresAt: datetime) -> Session:
        now = self._utcNow()

        if expiresAt.tzinfo is not None:
            expiresAt = expiresAt.astimezone(timezone.utc).replace(tzinfo=None)

        session = Session(
            IdSession=str(uuid4()),
            IdUser=IdUser,
            createdAt=now,
            lastActivityAt=now,
            expiresAt=expiresAt,
            isActive=True,
            revokedAt=None,
            revocationReason=None
        )

        return self.sessionRepository.create(session)

    def validate(self, IdSession: str, IdUser: int) -> None:
        self._validateSession(IdSession, IdUser, updateActivity=False)

    def activity(self, IdSession: str, IdUser: int) -> None:
        self._validateSession(IdSession, IdUser, updateActivity=True)

    def logout(self, IdSession: str, IdUser: int) -> None:

        try:
            session = self.sessionRepository.getByIdForUpdate(IdSession)

            if session is None or session.IdUser != IdUser:
                raise PermissionError("Sesión inválida.")

            if session.isActive:
                self._revoke(session, "LOGOUT")

            self.sessionRepository.saveChanges()

        except Exception:
            self.sessionRepository.rollback()
            raise

    def _validateSession(self, IdSession: str, IdUser: int, updateActivity: bool) -> None:

        try:
            session = self.sessionRepository.getByIdForUpdate(IdSession)

            if session is None or session.IdUser != IdUser:
                raise PermissionError("Sesión inválida.")

            if not session.isActive:
                if session.revocationReason == "IDLE_TIMEOUT":
                    raise PermissionError("La sesión expiró por inactividad.")

                raise PermissionError("La sesión ya no se encuentra activa.")

            now = self._utcNow()

            if now >= session.expiresAt:
                self._revoke(session, "TOKEN_EXPIRED")
                self.sessionRepository.saveChanges()

                raise PermissionError("La sesión expiró.")

            idleTimeout = timedelta(minutes=settings.SESSION_IDLE_TIMEOUT_MINUTES)

            if now - session.lastActivityAt >= idleTimeout:
                self._revoke(session, "IDLE_TIMEOUT")
                self.sessionRepository.saveChanges()

                raise PermissionError("La sesión expiró por inactividad.")

            if updateActivity:
                session.lastActivityAt = now

            self.sessionRepository.saveChanges()

        except Exception:
            self.sessionRepository.rollback()
            raise

    def _revoke(self, session: Session, reason: str) -> None:
        session.isActive = False
        session.revokedAt = self._utcNow()
        session.revocationReason = reason