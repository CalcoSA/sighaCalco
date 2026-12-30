from app.infrastructure.logging.loggerConfig import setupLogging, getLogger
from app.api.menuOptionController import router as menuOptionRouter
from app.api.exceptionHandler import registerExceptionHandlers
from app.infrastructure.db.connection import Base, engine
from app.api.authController import router as authRouter
from app.api.roleController import router as roleRouter
from app.api.userController import router as UserRouter
from fastapi.middleware.cors import CORSMiddleware
from app.infrastructure.db.config import settings
from app.infrastructure.db.base import Base
from fastapi import FastAPI, Request
from time import time

setupLogging()
logger = getLogger(__name__)

#app = FastAPI(title="Assistance API", version="1.0.0", root_path="/api")
app = FastAPI(title="SighaCalco Authentication API", version="1.0.0")

def getCorsOrigins() -> list[str]:
    return [
        origin.strip()
        for origin in settings.CORS_ALLOWED_ORIGINS.split(",")
        if origin.strip()
    ]

registerExceptionHandlers(app)

@app.middleware("http")
async def logRequests(request: Request, call_next):
    startTime = time()
    try:
        response = await call_next(request)
        durationMs = round((time() - startTime) * 1000, 2)
        logger.info(
            "Request finalizado | method=%s | path=%s | status=%s | duration_ms=%s | client=%s",
            request.method,
            request.url.path,
            response.status_code,
            durationMs,
            request.client.host if request.client else "unknown"
        )
        return response
    except Exception:
        durationMs = round((time() - startTime) * 1000, 2)
        logger.exception(
            "Error no controlado en request | method=%s | path=%s | duration_ms=%s | client=%s",
            request.method,
            request.url.path,
            durationMs,
            request.client.host if request.client else "unknown"
        )
        raise

origins = getCorsOrigins()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.APP_ENV in ("local", "development"):
    Base.metadata.create_all(bind=engine)

app.include_router(menuOptionRouter)
app.include_router(authRouter)
app.include_router(roleRouter)
app.include_router(UserRouter)

@app.get("/")
def root():
    logger.info("Health check ejecutado")
    return { "message": "API sighaCalco.Authentication funcionando correctamente" }