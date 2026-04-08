from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Client, Project, ProjectStatus
from app.schemas.dashboard import DashboardSummary, RecentProject


def build_dashboard_summary(db: Session) -> DashboardSummary:
    total_clients = db.scalar(select(func.count()).select_from(Client)) or 0
    total_projects = db.scalar(select(func.count()).select_from(Project)) or 0

    status_rows = db.execute(
        select(Project.status, func.count()).group_by(Project.status)
    ).all()
    projects_by_status = {status: 0 for status in ProjectStatus}
    for status, count in status_rows:
        projects_by_status[status] = int(count)

    recent_rows = db.execute(
        select(Project, Client.name)
        .join(Client, Project.client_id == Client.id)
        .order_by(Project.updated_at.desc())
        .limit(5)
    ).all()
    recent_projects = [
        RecentProject(
            id=project.id,
            client_id=project.client_id,
            client_name=client_name,
            name=project.name,
            status=project.status,
            budget=project.budget,
            updated_at=project.updated_at,
        )
        for project, client_name in recent_rows
    ]

    return DashboardSummary(
        total_clients=int(total_clients),
        total_projects=int(total_projects),
        projects_by_status=projects_by_status,
        recent_projects=recent_projects,
    )
