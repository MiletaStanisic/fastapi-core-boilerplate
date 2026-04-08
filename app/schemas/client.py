from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class PaginationMeta(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int


class ClientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    industry: str = Field(min_length=2, max_length=80)


class ClientRead(BaseModel):
    id: str
    name: str
    email: EmailStr
    industry: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ClientList(BaseModel):
    data: list[ClientRead]
    meta: PaginationMeta
