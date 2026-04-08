from __future__ import annotations

import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.security import require_roles
from app.db.models import Client
from app.db.session import get_db
from app.schemas.client import ClientCreate, ClientList, ClientRead, PaginationMeta

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("", response_model=ClientList)
def list_clients(
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(min_length=1)] = None,
) -> ClientList:
    base_statement = select(Client)
    if search:
        pattern = f"%{search.lower()}%"
        base_statement = base_statement.where(
            or_(
                func.lower(Client.name).like(pattern),
                func.lower(Client.email).like(pattern),
            )
        )

    total = db.scalar(select(func.count()).select_from(base_statement.subquery())) or 0
    items = db.execute(
        base_statement.order_by(Client.created_at.desc()).offset((page - 1) * limit).limit(limit)
    ).scalars()

    total_pages = max(1, math.ceil(total / limit)) if total > 0 else 1
    return ClientList(
        data=[ClientRead.model_validate(item) for item in items],
        meta=PaginationMeta(page=page, limit=limit, total=int(total), total_pages=total_pages),
    )


@router.post(
    "",
    response_model=ClientRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin", "manager"))],
)
def create_client(
    payload: ClientCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ClientRead:
    existing = db.scalar(select(Client).where(Client.email == payload.email))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Client with this email already exists",
        )

    client = Client(
        name=payload.name,
        email=str(payload.email),
        industry=payload.industry,
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return ClientRead.model_validate(client)


@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: str, db: Annotated[Session, Depends(get_db)]) -> ClientRead:
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return ClientRead.model_validate(client)
