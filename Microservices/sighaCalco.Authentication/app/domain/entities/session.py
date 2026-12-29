from sqlalchemy import String, DateTime, Boolean, ForeignKey
from app.infrastructure.db.connection import Base
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from typing import Optional

class Session(Base):
    __tablename__ = "sessions"

    IdSession: Mapped[str] = mapped_column(String(36), primary_key=True)
    IdUser: Mapped[int] = mapped_column(ForeignKey("authentication_user.IdUser"), nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    lastActivityAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    expiresAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    revokedAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    isActive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    revocationReason: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)