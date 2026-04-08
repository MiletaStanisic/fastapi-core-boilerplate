from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "fastapi-core-boilerplate"
    assert payload["status"] in {"ok", "degraded"}
    assert "database" in payload["dependencies"]
    assert "redis" in payload["dependencies"]


def test_docs_and_openapi_are_available(client: TestClient) -> None:
    docs = client.get("/docs")
    openapi = client.get("/openapi.json")
    assert docs.status_code == 200
    assert openapi.status_code == 200
