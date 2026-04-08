from __future__ import annotations

from fastapi.testclient import TestClient


def test_issue_token_success(client: TestClient) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "admin@example.com", "password": "admin123"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["token_type"] == "bearer"
    assert isinstance(payload["access_token"], str)
    assert len(payload["access_token"]) > 20


def test_issue_token_invalid_credentials(client: TestClient) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "admin@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
