from fastapi.testclient import TestClient

from app.main import app
from app.reports import build_csv
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item():
    storage.clear()
    titles = ["Перший запис", "Другий запис"]
    for title in titles:
        response = client.post("/items", json={"title": title})
        assert response.status_code == 201

    output = build_csv(storage.list_all())

    assert output.startswith("id,title,status,created_at")
    for title in titles:
        assert title in output
