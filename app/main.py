from __future__ import annotations

from fastapi import FastAPI

from app.core.config import get_settings
from app.db.session import create_all_tables
from app.routers.auth import router as auth_router
from app.routers.clients import router as clients_router
from app.routers.dashboard import router as dashboard_router
from app.routers.health import router as health_router
from app.routers.projects import router as projects_router

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Core FastAPI boilerplate for client/project operations.",
)


@app.on_event("startup")
def on_startup() -> None:
    create_all_tables()


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(clients_router)
app.include_router(projects_router)
app.include_router(dashboard_router)
