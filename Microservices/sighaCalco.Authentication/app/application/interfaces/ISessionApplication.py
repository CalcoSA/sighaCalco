from app.domain.entities.session import Session
from abc import ABC, abstractmethod
from datetime import datetime

class ISessionApplication(ABC):

    @abstractmethod
    def create(self, IdUser: int, expiresAt: datetime) -> Session:
        pass

    @abstractmethod
    def validate(self, IdSession: str, IdUser: int) -> None:
        pass

    @abstractmethod
    def activity(self, IdSession: str, IdUser: int) -> None:
        pass

    @abstractmethod
    def logout(self, IdSession: str, IdUser: int) -> None:
        pass