from app.application.interfaces.ISessionApplication import ISessionApplication
from app.api.dependencies.sessionDependency import getSessionApplication
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.application.services.JwtApplication import JwtApplication
from fastapi import Depends, HTTPException, status
from uuid import UUID
import jwt

security = HTTPBearer(auto_error=False)

def getAccessToken(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> str:

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debe iniciar sesión.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return credentials.credentials

def getTokenPayload(accessToken: str = Depends(getAccessToken)) -> dict:
    try:
        payload = JwtApplication.decodeToken(accessToken)

        requiredClaims = [
            "sub",
            "IdUser",
            "wordpressUserId",
            "userLogin",
            "roleIds",
            "roles",
            "exp",
            "sid"
        ]

        if any(claim not in payload for claim in requiredClaims):
            raise jwt.InvalidTokenError("El token no contiene los claims requeridos.")

        if type(payload["IdUser"]) is not int or payload["IdUser"] <= 0:
            raise jwt.InvalidTokenError("Identificador de usuario inválido.")

        if not isinstance(payload["sid"], str):
            raise jwt.InvalidTokenError("Identificador de sesión inválido.")

        try:
            UUID(payload["sid"])

        except ValueError:
            raise jwt.InvalidTokenError("Identificador de sesión inválido.")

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


def getCurrentPayload(payload: dict = Depends(getTokenPayload), sessionApplication: ISessionApplication = Depends(getSessionApplication)) -> dict:
    try:
        sessionApplication.validate(IdSession=payload["sid"], IdUser=payload["IdUser"])

        return payload

    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )