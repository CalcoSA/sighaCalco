from pydantic_settings import BaseSettings, SettingsConfigDict
from google.cloud import secretmanager
from pydantic import Field
import json
import os

class Settings(BaseSettings):

    APP_ENV: str = "local"

    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8002
    APP_DEBUG: bool = False

    JWT_SECRET_KEY: str = Field(repr=False)
    JWT_ALGORITHM: str = "HS256"

    INTEGRATION_PUBLIC_URL: str
    ONLYOFFICE_PUBLIC_URL: str
    ONLYOFFICE_JWT_SECRET: str = Field(repr=False)

    GENERATED_FILES_RETENTION_DAYS: int = Field(default=7, gt=0)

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

    secretId = f"sighacalco-{environment}-integration-config"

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
            "JWT_SECRET_KEY",
            "INTEGRATION_PUBLIC_URL",
            "ONLYOFFICE_PUBLIC_URL",
            "ONLYOFFICE_JWT_SECRET",
            "GENERATED_FILES_RETENTION_DAYS",
            "CORS_ALLOWED_ORIGINS"
        ]

        for key in requiredKeys:
            if not configData.get(key):
                raise ValueError(f"Falta configuración obligatoria: {key}")

        return Settings(_env_file=None, **configData)

    except Exception:
        raise RuntimeError(f"No se pudo cargar la configuración de {secretId}.") from None

settings = loadSettings()