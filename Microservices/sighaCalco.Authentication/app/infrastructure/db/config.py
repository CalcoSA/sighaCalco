from pydantic_settings import BaseSettings, SettingsConfigDict
from google.cloud import secretmanager
from pydantic import Field
import json
import os

class Settings(BaseSettings):

    APP_ENV: str = "local"

    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str = Field(repr=False)
    DB_PORT: int
    DB_NAME: str

    WP_DB_HOST: str
    WP_DB_USER: str
    WP_DB_PASSWORD: str = Field(repr=False)
    WP_DB_PORT: int
    WP_DB_NAME: str

    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000
    APP_DEBUG: bool = False

    JWT_SECRET_KEY: str = Field(repr=False)
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480

    INTRANET_SSO_SECRET: str = Field(repr=False)
    INTRANET_SSO_EXPIRE_SECONDS: int = 120

    PUBLIC_BASE_URL: str = "http://localhost:5173"
    UPLOAD_DIR: str = "uploads"

    SESSION_IDLE_TIMEOUT_MINUTES: int = 15

    CORS_ALLOWED_ORIGINS: str

    model_config = SettingsConfigDict(
        env_file=None,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True
    )

def loadSettings() -> Settings:

    appEnv = os.getenv("APP_ENV", "local").strip().lower()

    if appEnv in ("local", "development"):
        return Settings(_env_file=".env", APP_ENV=appEnv)

    if appEnv not in ("qa", "production"):
        raise RuntimeError("APP_ENV no válido.")

    projectId = os.getenv("GCP_PROJECT_ID", "calco-sa-508817")

    environment = "prod" if appEnv == "production" else "qa"

    secretId = f"sighacalco-{environment}-auth-config"

    secretName = (f"projects/{projectId}/secrets/" f"{secretId}/versions/latest")

    try:
        with secretmanager.SecretManagerServiceClient() as client:
            response = client.access_secret_version(request={"name": secretName}, timeout=15)

        secretValue = response.payload.data.decode("utf-8")

        configData = json.loads(secretValue)

        if not isinstance(configData, dict):
            raise ValueError("Configuración inválida.")

        configData["APP_ENV"] = appEnv

        requiredKeys = [
            "DB_HOST",
            "DB_USER",
            "DB_PASSWORD",
            "DB_PORT",
            "DB_NAME",
            "WP_DB_HOST",
            "WP_DB_USER",
            "WP_DB_PASSWORD",
            "WP_DB_PORT",
            "WP_DB_NAME",
            "JWT_SECRET_KEY",
            "INTRANET_SSO_SECRET",
            "CORS_ALLOWED_ORIGINS"
        ]

        for key in requiredKeys:
            if not configData.get(key):
                raise ValueError(f"Falta configuración obligatoria: {key}")

        return Settings(_env_file=None, **configData)

    except Exception:
        raise RuntimeError(f"No se pudo cargar la configuración de {secretId}.") from None

settings = loadSettings()