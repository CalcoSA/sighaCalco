from app.infrastructure.config import settings
import jwt

class JwtApplication:

    @staticmethod
    def decodeToken(token: str) -> dict:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["exp"]}
        )