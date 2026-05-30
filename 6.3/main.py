import json
import secrets

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from auth import auth_user, fake_users_db, get_password_hash
from config import AppMode, DOCS_PASSWORD, DOCS_USER, MODE
from models import User, UserInDB

app = FastAPI(
    title="Задание 6.3 — Docs Management",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

security = HTTPBasic()


def verify_docs_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, DOCS_USER)
    correct_password = secrets.compare_digest(credentials.password, DOCS_PASSWORD)

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials for docs",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


if MODE == AppMode.DEV:

    @app.get("/docs", include_in_schema=False)
    def custom_swagger_ui(username: str = Depends(verify_docs_credentials)):
        # Генерируем схему и встраиваем прямо в HTML —
        # тогда Swagger UI не делает отдельный fetch на /openapi.json
        openapi_schema = get_openapi(
            title=app.title, version="1.0.0", routes=app.routes
        )
        openapi_json = json.dumps(openapi_schema)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{app.title}</title>
            <meta charset="utf-8"/>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <link rel="stylesheet" type="text/css"
                href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
        </head>
        <body>
        <div id="swagger-ui"></div>
        <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
        <script>
            const spec = {openapi_json};
            SwaggerUIBundle({{
                spec: spec,
                dom_id: '#swagger-ui',
                presets: [SwaggerUIBundle.presets.apis, SwaggerUIBundle.SwaggerUIStandalonePreset],
                layout: "BaseLayout"
            }})
        </script>
        </body>
        </html>
        """
        return HTMLResponse(html)

    @app.get("/openapi.json", include_in_schema=False)
    def custom_openapi(username: str = Depends(verify_docs_credentials)):
        return JSONResponse(
            get_openapi(title=app.title, version="1.0.0", routes=app.routes)
        )

    @app.get("/redoc", include_in_schema=False)
    def redoc_hidden():
        raise HTTPException(status_code=404, detail="Not Found")

else:

    @app.get("/docs", include_in_schema=False)
    def docs_prod():
        raise HTTPException(status_code=404, detail="Not Found")

    @app.get("/openapi.json", include_in_schema=False)
    def openapi_prod():
        raise HTTPException(status_code=404, detail="Not Found")

    @app.get("/redoc", include_in_schema=False)
    def redoc_prod():
        raise HTTPException(status_code=404, detail="Not Found")


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
    if user.username in fake_users_db:
        raise HTTPException(status_code=409, detail="User already exists")
    hashed = get_password_hash(user.password)
    fake_users_db[user.username] = UserInDB(
        username=user.username, hashed_password=hashed
    )
    return {"message": f"User '{user.username}' successfully registered"}


@app.get("/login")
def login(current_user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {current_user.username}!"}