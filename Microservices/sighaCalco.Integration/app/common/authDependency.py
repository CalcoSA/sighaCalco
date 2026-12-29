from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.application.services.JwtApplication import JwtApplication
from fastapi import Depends, HTTPException, status
import jwt

security = HTTPBearer(auto_error=False)

def getCurrentPayload(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> dict:

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debe iniciar sesión.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = JwtApplication.decodeToken(credentials.credentials)

        requiredClaims = [
            "sub",
            "IdUser",
            "wordpressUserId",
            "userLogin",
            "roleIds",
            "roles",
            "exp"
        ]

        if any(claim not in payload for claim in requiredClaims):
            raise jwt.InvalidTokenError("El token no contiene los claims requeridos.")

        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión expiró.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido.",
            headers={"WWW-Authenticate": "Bearer"}
        )