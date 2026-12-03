import pytest
from fastapi.testclient import TestClient

from app.main import app

BASE = "/api/employee"


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def valid_payload(**overrides):
    data = {"name": "Juan Perez", "phone": 8095551234, "birthdate": "1990-05-17"}
    data["phone"] = 809555123
    data.update(overrides)
    return data


def test_crud_roundtrip(client):
    created_ids = []
    try:
        response = client.post(BASE, json=valid_payload(name="  Juan Perez  "))
        assert response.status_code == 201, response.text
        created = response.json()
        created_ids.append(created["id"])
        assert isinstance(created["id"], int)
        assert created["name"] == "Juan Perez"
        assert created["phone"] == 809555123
        assert created["birthdate"] == "1990-05-17"

        response = client.get(f"{BASE}/{created['id']}")
        assert response.status_code == 200
        assert response.json() == created

        response = client.get(BASE)
        assert response.status_code == 200
        assert any(item["id"] == created["id"] for item in response.json())

        updated_payload = {"name": "Maria Lopez", "phone": 829555000, "birthdate": "1985-12-01"}
        response = client.put(f"{BASE}/{created['id']}", json=updated_payload)
        assert response.status_code == 200, response.text
        updated = response.json()
        assert updated == {"id": created["id"], **updated_payload}

        response = client.get(f"{BASE}/{created['id']}")
        assert response.json() == updated

        response = client.delete(f"{BASE}/{created['id']}")
        assert response.status_code == 204
        assert response.content == b""
        created_ids.remove(created["id"])

        response = client.get(f"{BASE}/{created['id']}")
        assert response.status_code == 404
    finally:
        for record_id in created_ids:
            client.delete(f"{BASE}/{record_id}")


def test_not_found(client):
    missing_id = 2147483000
    assert client.get(f"{BASE}/{missing_id}").status_code == 404
    assert client.put(f"{BASE}/{missing_id}", json=valid_payload()).status_code == 404
    assert client.delete(f"{BASE}/{missing_id}").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"phone": 809555123, "birthdate": "1990-05-17"},
        {"name": "Juan", "birthdate": "1990-05-17"},
        {"name": "Juan", "phone": 809555123},
        {"name": None, "phone": 809555123, "birthdate": "1990-05-17"},
        {"name": "   ", "phone": 809555123, "birthdate": "1990-05-17"},
        {"name": "x" * 256, "phone": 809555123, "birthdate": "1990-05-17"},
        {"name": "Juan", "phone": None, "birthdate": "1990-05-17"},
        {"name": "Juan", "phone": 99999999999, "birthdate": "1990-05-17"},
        {"name": "Juan", "phone": "abc", "birthdate": "1990-05-17"},
        {"name": "Juan", "phone": 809555123, "birthdate": "not-a-date"},
        {"name": "Juan", "phone": 809555123, "birthdate": None},
        {"name": "Juan", "phone": 809555123, "birthdate": "1990-05-17", "extra": 1},
    ],
)
def test_create_validation(client, payload):
    response = client.post(BASE, json=payload)
    assert response.status_code == 422


def test_update_requires_full_payload(client):
    response = client.post(BASE, json=valid_payload())
    assert response.status_code == 201
    record_id = response.json()["id"]
    try:
        response = client.put(f"{BASE}/{record_id}", json={"name": "Only Name"})
        assert response.status_code == 422
        response = client.get(f"{BASE}/{record_id}")
        assert response.json()["name"] == "Juan Perez"
    finally:
        client.delete(f"{BASE}/{record_id}")
