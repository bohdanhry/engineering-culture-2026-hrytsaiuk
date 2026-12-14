from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_nonexistent_item_returns_404_with_detail():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"


def test_post_without_title_returns_422_and_names_the_field():
    storage.clear()

    response = client.post("/items", json={})

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert isinstance(detail, list)
    assert "title" in detail[-1]["loc"]


def test_delete_nonexistent_item_returns_404_with_detail():
    storage.clear()

    response = client.delete("/items/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"
