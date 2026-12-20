from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_export_csv_includes_item_with_comma():
    storage.clear()
    title = "Заявка, з комою"

    created = client.post("/items", json={"title": title})
    assert created.status_code == 201

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert title in response.text
