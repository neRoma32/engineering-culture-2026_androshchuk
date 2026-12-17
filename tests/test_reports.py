import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


@pytest.fixture
def export_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    yield tmp_path / "exports"
    storage.clear()


def test_export_contains_every_item(export_dir):
    expected = []
    for title in ('Принтер, "кафедра"', "Монітор"):
        created = client.post("/items", json={"title": title})
        assert created.status_code == 201
        item = created.json()
        expected.append((str(item["id"]), title, item["status"]))

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    csv_rows = csv.DictReader(io.StringIO(response.text))
    assert csv_rows.fieldnames == ["id", "title", "status", "created_at"]
    rows = list(csv_rows)
    assert [(r["id"], r["title"], r["status"]) for r in rows] == expected
    assert all(r["created_at"] for r in rows)
    assert (export_dir / "items.csv").read_bytes() == response.content


@pytest.mark.parametrize("absolute", [False, True], ids=["relative", "absolute"])
def test_export_rejects_outside_path(export_dir, absolute):
    outside = export_dir.parent / "fixture.csv"
    outside.write_text("sentinel", encoding="utf-8")
    filename = str(outside) if absolute else "../fixture.csv"

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert outside.read_text(encoding="utf-8") == "sentinel"
    assert response.status_code == 400


def test_empty_export_with_custom_name(export_dir):
    response = client.get("/reports/export.csv", params={"filename": "empty.csv"})

    assert response.status_code == 200
    assert response.text == "id,title,status,created_at\r\n"
    assert (export_dir / "empty.csv").read_bytes() == response.content


def test_export_does_not_follow_symlink(export_dir):
    export_dir.mkdir()
    outside = export_dir.parent / "fixture.csv"
    outside.write_text("sentinel", encoding="utf-8")
    (export_dir / "items.csv").symlink_to(outside)

    response = client.get("/reports/export.csv")

    assert outside.read_text(encoding="utf-8") == "sentinel"
    assert response.status_code == 400
