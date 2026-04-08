from __future__ import annotations

import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import require_roles
from app.db.models import Client, Project, ProjectStatus
from app.db.session import get_db
from app.schemas.client import PaginationMeta
from app.schemas.project import ProjectCreate, ProjectList, ProjectRead, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=ProjectList)
def list_projects(
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    status_filter: Annotated[ProjectStatus | None, Query(alias="status")] = None,
    client_id: str | None = None,
) -> ProjectList:
    base_statement = select(Project)
    if status_filter is not None:
        base_statement = base_statement.where(Project.status == status_filter)
    if client_id is not None:
        base_statement = base_statement.where(Project.client_id == client_id)

    total = db.scalar(select(func.count()).select_from(base_statement.subquery())) or 0
    items = db.execute(
        base_statement.order_by(Project.updated_at.desc()).offset((page - 1) * limit).limit(limit)
    ).scalars()

    total_pages = max(1, math.ceil(total / limit)) if total > 0 else 1
    return ProjectList(
        data=[ProjectRead.model_validate(item) for item in items],
        meta=PaginationMeta(page=page, limit=limit, total=int(total), total_pages=total_pages),
    )


@router.post(
    "",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin", "manager"))],
)
def create_project(payload: ProjectCreate, db: Annotated[Session, Depends(get_db)]) -> ProjectRead:
    client = db.get(Client, payload.client_id)
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unknown client",
        )

    project = Project(
        client_id=payload.client_id,
        name=payload.name,
        status=payload.status,
        budget=payload.budget,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return ProjectRead.model_validate(project)


@router.patch(
    "/{project_id}",
    response_model=ProjectRead,
    dependencies=[Depends(require_roles("admin", "manager"))],
)
def update_project(
    project_id: str,
    payload: ProjectUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> ProjectRead:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")

    for field_name, value in updates.items():
        setattr(project, field_name, value)

    db.add(project)
    db.commit()
    db.refresh(project)
    return ProjectRead.model_validate(project)
