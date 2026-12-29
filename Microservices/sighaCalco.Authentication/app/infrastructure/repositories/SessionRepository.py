from app.domain.interfaces.ISessionRepository import ISessionRepository
from app.domain.entities.session import Session as SessionEntity
from sqlalchemy.orm import Session

class SessionRepository(ISessionRepository):

    def __init__(self, db: Session):
        self.db = db

    def create(self, session: SessionEntity) -> SessionEntity:
        try:
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)

            return session

        except Exception:
            self.db.rollback()
            raise

    def getByIdForUpdate(self, IdSession: str) -> SessionEntity | None:
        return (
            self.db.query(SessionEntity)
            .filter(SessionEntity.IdSession == IdSession)
            .with_for_update()
            .first()
        )

    def saveChanges(self) -> None:
        try:
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def rollback(self) -> None:
        self.db.rollback()