from app.domain.entities.session import Session
from abc import ABC, abstractmethod

class ISessionRepository(ABC):

    @abstractmethod
    def create(self, session: Session) -> Session:
        pass

    @abstractmethod
    def getByIdForUpdate(self, IdSession: str) -> Session | None:
        pass

    @abstractmethod
    def saveChanges(self) -> None:
        pass

    @abstractmethod
    def rollback(self) -> None:
        pass