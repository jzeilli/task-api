"""Application entry point. Run with:  uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from .database import init_db
from .errors import register_error_handlers
from .routers import tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # make sure the table exists before serving requests
    yield


app = FastAPI(
    title="Task API",
    version="1.0.0",
    description=(
        "Manage a to-do list: create, read, update and delete tasks.\n\n"
        "No authentication is required. All errors use the shape "
        '`{"error": {"code": "...", "message": "..."}}`.'
    ),
    lifespan=lifespan,
)
register_error_handlers(app)
app.include_router(tasks.router)


def custom_openapi() -> dict:
    """Remove FastAPI's automatic 422 entries, because this API returns 400 instead."""
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version,
                         description=app.description, routes=app.routes)
    for path in schema["paths"].values():
        for operation in path.values():
            operation["responses"].pop("422", None)
    for unused in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(unused, None)
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
