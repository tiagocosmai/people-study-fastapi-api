from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.responses import RedirectResponse

from app.database import ensure_indexes, get_client
from app.errors import register_exception_handlers
from app.routers import auth, health, people, users
from app.seed import ensure_seed


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await ensure_indexes()
    await ensure_seed()
    yield
    get_client().close()


app = FastAPI(
    title="people-study-fastapi-api",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(people.router)


@app.get("/api-docs", include_in_schema=False)
@app.get("/swagger", include_in_schema=False)
async def redirect_docs():
    return RedirectResponse(url="/docs")


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )
    comps = openapi_schema.setdefault("components", {})
    comps.setdefault("securitySchemes", {})["JWT-auth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    for path_item in openapi_schema.get("paths", {}).values():
        for op in path_item.values():
            if not isinstance(op, dict):
                continue
            path = op.get("tags") or []
            if path and path[0] in ("Users", "People"):
                op["security"] = [{"JWT-auth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
