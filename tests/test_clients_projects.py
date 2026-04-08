from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_and_list_clients(client: TestClient, manager_token: str) -> None:
    create_response = client.post(
        "/clients",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={
            "name": "Acme Manufacturing",
            "email": "ops@acme.io",
            "industry": "Manufacturing",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == "Acme Manufacturing"

    list_response = client.get("/clients")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["meta"]["total"] == 1
    assert payload["data"][0]["email"] == "ops@acme.io"


def test_duplicate_client_email_rejected(client: TestClient, manager_token: str) -> None:
    body = {
        "name": "Cloud Transit",
        "email": "team@cloud-transit.io",
        "industry": "Logistics",
    }
    first = client.post("/clients", headers={"Authorization": f"Bearer {manager_token}"}, json=body)
    assert first.status_code == 201

    second = client.post(
        "/clients",
        headers={"Authorization": f"Bearer {manager_token}"},
        json=body,
    )
    assert second.status_code == 409


def test_project_lifecycle_and_dashboard(
    client: TestClient,
    manager_token: str,
) -> None:
    client_response = client.post(
        "/clients",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={
            "name": "MedFirst",
            "email": "contact@medfirst.io",
            "industry": "Healthcare",
        },
    )
    assert client_response.status_code == 201
    client_id = client_response.json()["id"]

    create_project = client.post(
        "/projects",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={
            "client_id": client_id,
            "name": "Onboarding Portal",
            "status": "backlog",
            "budget": 45000,
        },
    )
    assert create_project.status_code == 201
    project_id = create_project.json()["id"]

    patch_project = client.patch(
        f"/projects/{project_id}",
        headers={"Authorization": f"Bearer {manager_token}"},
        json={"status": "in_progress"},
    )
    assert patch_project.status_code == 200
    assert patch_project.json()["status"] == "in_progress"

    dashboard = client.get("/dashboard/summary")
    assert dashboard.status_code == 200
    data = dashboard.json()
    assert data["total_clients"] == 1
    assert data["total_projects"] == 1
    assert data["projects_by_status"]["in_progress"] == 1
