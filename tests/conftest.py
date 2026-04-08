from __future__ import annotations

# ruff: noqa: E402, I001

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_fastapi_core.db"
os.environ["REDIS_URL"] = "redis://localhost:6399/0"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["JWT_EXPIRES_MINUTES"] = "240"

from app.core.config import get_settings

get_settings.cache_clear()

from app.db.base import Base
from app.db.session import engine
from app.main import app


@pytest.fixture(autouse=True)
def reset_database() -> Generator[None, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def manager_token(client: TestClient) -> str:
    response = client.post(
        "/auth/token",
        data={"username": "manager@example.com", "password": "manager123"},
    )
    assert response.status_code == 200
    payload = response.json()
    return payload["access_token"]


@pytest.fixture
def admin_token(client: TestClient) -> str:
    response = client.post(
        "/auth/token",
        data={"username": "admin@example.com", "password": "admin123"},
    )
    assert response.status_code == 200
    payload = response.json()
    return payload["access_token"]
