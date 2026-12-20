from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_export_csv_includes_item_with_comma(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    title = "Заявка, з комою"

    created = client.post("/items", json={"title": title})
    assert created.status_code == 201

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert title in response.text


def test_export_csv_filename_cannot_escape_workdir(tmp_path, monkeypatch):
    storage.clear()
    work_dir = tmp_path / "work"
    work_dir.mkdir()
    monkeypatch.chdir(work_dir)

    client.get("/reports/export.csv", params={"filename": "../escaped.csv"})
    assert not (work_dir / "escaped.csv").exists()
    assert not (tmp_path / "escaped.csv").exists()
