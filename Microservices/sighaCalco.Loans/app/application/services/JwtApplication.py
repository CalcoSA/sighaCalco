from app.infrastructure.db.config import settings
import jwt

class JwtApplication:

    @staticmethod
    def decodeToken(token: str) -> dict:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])