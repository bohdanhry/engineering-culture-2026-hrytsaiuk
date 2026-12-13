from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_patch_status_keeps_title():
    storage.clear()

    created = client.post("/items", json={"title": "Семінар"})
    item_id = created.json()["id"]

    updated = client.patch(f"/items/{item_id}", json={"status": "in_progress"})
    assert updated.status_code == 200
    data = updated.json()
    assert data["status"] == "in_progress"
    assert data["title"] == "Семінар"


def test_patch_title_keeps_status():
    storage.clear()

    created = client.post("/items", json={"title": "Стара назва", "status": "done"})
    item_id = created.json()["id"]

    updated = client.patch(f"/items/{item_id}", json={"title": "Нова назва"})
    assert updated.status_code == 200
    data = updated.json()
    assert data["title"] == "Нова назва"
    assert data["status"] == "done"


def test_patch_null_title_keeps_existing_title():
    storage.clear()

    created = client.post("/items", json={"title": "Стара назва"})
    item_id = created.json()["id"]

    updated = client.patch(f"/items/{item_id}", json={"title": None})
    assert updated.status_code == 200
    assert updated.json()["title"] == "Стара назва"


def test_patch_nonexistent_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})
    assert response.status_code == 404


def test_deleted_item_is_removed_from_list():
    storage.clear()

    created = client.post("/items", json={"title": "Бронювання"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    deleted = client.delete(f"/items/{item_id}")
    assert deleted.status_code == 204

    items = client.get("/items").json()
    assert all(item["id"] != item_id for item in items)


def test_delete_nonexistent_item_returns_404():
    storage.clear()

    response = client.delete("/items/999")
    assert response.status_code == 404
