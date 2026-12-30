from app.infrastructure.repositories.SessionRepository import SessionRepository
from app.application.interfaces.ISessionApplication import ISessionApplication
from app.application.services.SessionApplication import SessionApplication
from app.infrastructure.db.connection import getDb
from sqlalchemy.orm import Session
from fastapi import Depends

def getSessionApplication(db: Session = Depends(getDb)) -> ISessionApplication:
    sessionRepository = SessionRepository(db)
    return SessionApplication(sessionRepository)