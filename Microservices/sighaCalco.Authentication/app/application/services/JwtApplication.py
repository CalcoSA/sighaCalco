from datetime import datetime, timedelta, timezone
from app.infrastructure.db.config import settings
import jwt

class JwtApplication:

    @staticmethod
    def getExpiration() -> datetime:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)

        return expire.replace(microsecond=0)

    @staticmethod
    def createToken(payload: dict, expiresAt: datetime | None = None) -> str:

        if expiresAt is None:
            expiresAt = JwtApplication.getExpiration()

        data = payload.copy()

        data.update({
            "iat": datetime.now(timezone.utc),
            "exp": expiresAt
        })

        return jwt.encode(data, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    @staticmethod
    def decodeToken(token: str) -> dict:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require": ["exp", "iat", "sub", "sid"]
            }
        )