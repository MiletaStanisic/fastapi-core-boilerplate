from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.db.models import ProjectStatus


class RecentProject(BaseModel):
    id: str
    client_id: str
    client_name: str
    name: str
    status: ProjectStatus
    budget: float
    updated_at: datetime


class DashboardSummary(BaseModel):
    total_clients: int
    total_projects: int
    projects_by_status: dict[ProjectStatus, int]
    recent_projects: list[RecentProject]


class HealthResponse(BaseModel):
    status: str
    service: str
    dependencies: dict[str, str]
