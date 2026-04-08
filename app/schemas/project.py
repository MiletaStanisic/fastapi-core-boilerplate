from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.db.models import ProjectStatus
from app.schemas.client import PaginationMeta


class ProjectCreate(BaseModel):
    client_id: str = Field(min_length=1)
    name: str = Field(min_length=2, max_length=160)
    status: ProjectStatus = ProjectStatus.backlog
    budget: float = Field(ge=0)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    status: ProjectStatus | None = None
    budget: float | None = Field(default=None, ge=0)


class ProjectRead(BaseModel):
    id: str
    client_id: str
    name: str
    status: ProjectStatus
    budget: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectList(BaseModel):
    data: list[ProjectRead]
    meta: PaginationMeta
