from app.api.dependencies.authDependency import getCurrentPayload, getTokenPayload, getAccessToken
from app.application.services.WordpressPasswordApplication import WordpressPasswordApplication
from app.infrastructure.repositories.WordpressUserRepository import WordpressUserRepository
from app.application.interfaces.ISessionApplication import ISessionApplication
from app.infrastructure.repositories.UserRepository import UserRepository
from app.infrastructure.repositories.RoleRepository import RoleRepository
from app.application.interfaces.IAuthApplication import IAuthApplication
from app.api.dependencies.sessionDependency import getSessionApplication
from app.application.services.AuthApplication import AuthApplication
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.infrastructure.db.wordpressConnection import getWordpressDb
from app.domain.dtos.AuthDto import LoginDto, AuthResponseDto
from app.domain.dtos.ApiResponseDto import apiResponseDto
from app.infrastructure.db.connection import getDb
from app.infrastructure.db.config import settings
from sqlalchemy.orm import Session
import logging
import os

router = APIRouter(prefix="/authentication/auth", tags=["auth"])

logger = logging.getLogger(__name__)

APP_ENV = settings.APP_ENV

def getAuthApplication(db: Session = Depends(getDb), wpDb: Session = Depends(getWordpressDb), sessionApplication: ISessionApplication = Depends(getSessionApplication)) -> IAuthApplication:
    userRepository = UserRepository(db)
    wordpressUserRepository = WordpressUserRepository(wpDb)
    wordpressPassword = WordpressPasswordApplication()
    roleRepository = RoleRepository(db)

    return AuthApplication(
        userRepository,
        wordpressUserRepository,
        wordpressPassword,
        roleRepository,
        sessionApplication
    )

def getSafeLoginUser(loginData: LoginDto) -> str:
    return (
        getattr(loginData, "userLogin", None)
        or getattr(loginData, "username", None)
        or getattr(loginData, "user", None)
        or "N/A"
    )

@router.post("/login", response_model=apiResponseDto[AuthResponseDto])
def login(loginData: LoginDto, service: IAuthApplication = Depends(getAuthApplication)):
    try:
        logger.info("Intentando inicio de sesión | user=%s", getSafeLoginUser(loginData))
        data = service.login(loginData)
        logger.info("Inicio de sesión correcto | user=%s", getSafeLoginUser(loginData))
        return apiResponseDto(isSuccess=True, Message="Inicio de sesión correcto.", result=data)

    except ValueError as e:
        logger.warning("Credenciales inválidas | user=%s | error=%s", getSafeLoginUser(loginData), str(e))
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    except PermissionError as e:
        logger.warning("Usuario sin permisos de acceso | user=%s | error=%s", getSafeLoginUser(loginData), str(e))
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    except Exception as e:
        safeUser = getSafeLoginUser(loginData)
        logger.exception("Error inesperado al iniciar sesión. Usuario=%s", safeUser)
        detail = "Error al iniciar sesión."

        if APP_ENV in ["development", "qa", "local"]:
            detail = f"Error al iniciar sesión: {str(e)}"

        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)

@router.get("/intranet-access", response_model=apiResponseDto[AuthResponseDto])
def intranetAccess(userLogin: str = Query(...), ts: int = Query(...), sig: str = Query(...), service: IAuthApplication = Depends(getAuthApplication)):
    try:
        logger.info("Validando acceso desde intranet | userLogin=%s", userLogin)
        data = service.intranetAccess(userLogin, ts, sig)
        logger.info("Acceso desde intranet correcto | userLogin=%s", userLogin)
        return apiResponseDto(isSuccess=True, Message="Acceso desde intranet correcto.", result=data)

    except PermissionError as e:
        logger.warning("Acceso desde intranet denegado | userLogin=%s | error=%s", userLogin, str(e))
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    except Exception as e:
        logger.exception("Error inesperado al validar acceso desde intranet. Usuario=%s", userLogin)
        detail = "Error al validar el acceso desde intranet."

        if APP_ENV in ["development", "qa", "local"]:
            detail = f"Error al validar el acceso desde intranet: {str(e)}"

        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)

@router.get("/me", response_model=apiResponseDto[AuthResponseDto])
def me(payload: dict = Depends(getCurrentPayload), accessToken: str = Depends(getAccessToken), service: IAuthApplication = Depends(getAuthApplication)):
    try:
        wordpressUserId = payload.get("wordpressUserId")

        if wordpressUserId is None:
            raise PermissionError("Token inválido. No contiene usuario de WordPress.")

        logger.info("Consultando usuario autenticado | wordpressUserId=%s", wordpressUserId)
        data = service.getCurrentUser(wordpressUserId, accessToken)

        return apiResponseDto(isSuccess=True, Message="Usuario autenticado obtenido correctamente.", result=data)

    except PermissionError as e:
        logger.warning("No se pudo obtener usuario autenticado | error=%s", str(e))
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    except Exception:
        logger.exception("Error al obtener el usuario autenticado")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error al obtener el usuario autenticado.")

@router.post("/activity", response_model=apiResponseDto[bool])
def activity(payload: dict = Depends(getTokenPayload), sessionApplication: ISessionApplication = Depends(getSessionApplication)):
    try:
        sessionApplication.activity(IdSession=payload["sid"], IdUser=payload["IdUser"])

        return apiResponseDto(isSuccess=True, Message="Actividad registrada correctamente.", result=True)

    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e), headers={"WWW-Authenticate": "Bearer"})

    except Exception:
        logger.exception("Error al registrar actividad de la sesión")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error al registrar la actividad.")

@router.post("/logout", response_model=apiResponseDto[bool])
def logout(payload: dict = Depends(getTokenPayload), sessionApplication: ISessionApplication = Depends(getSessionApplication)):
    try:
        sessionApplication.logout(IdSession=payload["sid"], IdUser=payload["IdUser"])

        logger.info("Sesión cerrada correctamente | IdUser=%s", payload["IdUser"])
        return apiResponseDto(isSuccess=True, Message="Sesión cerrada correctamente.", result=True)

    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e), headers={"WWW-Authenticate": "Bearer"})

    except Exception:
        logger.exception("Error al cerrar la sesión")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error al cerrar la sesión.")

@router.get("/session/validate", response_model=apiResponseDto[bool])
def validateSession(payload: dict = Depends(getCurrentPayload)):
    return apiResponseDto(isSuccess=True, Message="Sesión válida.", result=True)