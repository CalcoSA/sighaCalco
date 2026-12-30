import urllib.request
import base64
import json
import os

def getOnlyOfficeSecret() -> str:

    appEnv = os.environ["APP_ENV"].strip().lower()

    if appEnv not in ("qa", "production"):
        raise RuntimeError("APP_ENV no válido.")

    projectId = os.getenv("GCP_PROJECT_ID", "calco-sa-508817")

    environment = "prod" if appEnv == "production" else "qa"

    secretId = f"sighacalco-{environment}-onlyoffice-config"

    metadataUrl = (
        "http://metadata.google.internal/computeMetadata/v1/"
        "instance/service-accounts/default/token"
    )

    metadataRequest = urllib.request.Request(metadataUrl, headers={"Metadata-Flavor": "Google"})

    with urllib.request.urlopen(metadataRequest, timeout=15) as response:
        tokenData = json.load(response)

    accessToken = tokenData["access_token"]

    secretUrl = (
        "https://secretmanager.googleapis.com/v1/"
        f"projects/{projectId}/secrets/"
        f"{secretId}/versions/latest:access"
    )

    secretRequest = urllib.request.Request(
        secretUrl,
        headers={
            "Authorization": f"Bearer {accessToken}"
        }
    )

    with urllib.request.urlopen(
        secretRequest,
        timeout=15
    ) as response:
        secretData = json.load(response)

    payload = base64.b64decode(
        secretData["payload"]["data"]
    ).decode("utf-8")

    configData = json.loads(payload)

    jwtSecret = configData.get("ONLYOFFICE_JWT_SECRET")

    if not isinstance(jwtSecret, str) or not jwtSecret.strip():
        raise RuntimeError("ONLYOFFICE_JWT_SECRET no está configurado.")

    return jwtSecret

def main():
    try:
        jwtSecret = getOnlyOfficeSecret()

    except Exception:
        raise RuntimeError("No se pudo cargar la configuración de ONLYOFFICE.") from None

    os.environ["JWT_ENABLED"] = "true"
    os.environ["JWT_SECRET"] = jwtSecret
    os.environ["JWT_HEADER"] = "Authorization"

    print("Configuración de ONLYOFFICE cargada correctamente.", flush=True)

    os.execv(
        "/bin/bash",
        [
            "/bin/bash",
            "/app/ds/run-document-server.sh"
        ]
    )

if __name__ == "__main__":
    main()