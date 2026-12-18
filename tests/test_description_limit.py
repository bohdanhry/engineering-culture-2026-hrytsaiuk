from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_item_description_over_limit_returns_422():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Запис", "description": "x" * 1001},
    )

    assert response.status_code == 422


def test_create_item_description_at_limit_returns_201():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Запис", "description": "x" * 1000},
    )

    assert response.status_code == 201


def test_patch_item_description_over_limit_returns_422():
    storage.clear()
    created = client.post("/items", json={"title": "Запис"})
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"description": "x" * 1001},
    )

    assert response.status_code == 422


def test_patch_item_description_at_limit_returns_200():
    storage.clear()
    created = client.post("/items", json={"title": "Запис"})
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"description": "x" * 1000},
    )

    assert response.status_code == 200
