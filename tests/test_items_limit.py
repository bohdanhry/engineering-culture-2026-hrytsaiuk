from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_items_respects_max_items_limit(monkeypatch):
    storage.clear()
    monkeypatch.setattr(storage, "max_items", 2, raising=False)

    first = client.post("/items", json={"title": "Перший"})
    second = client.post("/items", json={"title": "Другий"})
    third = client.post("/items", json={"title": "Третій"})

    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 409
    assert "detail" in third.json()

    listed = client.get("/items")
    assert listed.status_code == 200
    assert len(listed.json()) == 2


def test_delete_frees_slot_for_new_item_under_limit(monkeypatch):
    storage.clear()
    monkeypatch.setattr(storage, "max_items", 2, raising=False)

    first = client.post("/items", json={"title": "Перший"})
    second = client.post("/items", json={"title": "Другий"})
    assert first.status_code == 201
    assert second.status_code == 201

    blocked = client.post("/items", json={"title": "Лишній"})
    assert blocked.status_code == 409

    first_id = first.json()["id"]
    deleted = client.delete(f"/items/{first_id}")
    assert deleted.status_code == 204

    replacement = client.post("/items", json={"title": "Новий"})
    assert replacement.status_code == 201

    listed = client.get("/items")
    assert listed.status_code == 200
    assert len(listed.json()) == 2
