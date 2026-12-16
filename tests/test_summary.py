import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_lists_items(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    storage.clear()
    try:
        item = client.post("/items", json={"title": "Перший запис"}).json()
        response = client.get("/summary", headers={"X-Internal-Key": "test-key"})

        assert response.status_code == 200
        assert response.text == f"Записів: 1\n#{item['id']} [new] Перший запис\n"
    finally:
        storage.clear()


def test_summary_without_key_is_rejected(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    assert client.get("/summary").status_code == 401


def test_summary_rejects_wrong_key(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    response = client.get("/summary", headers={"X-Internal-Key": "wrong-key"})
    assert response.status_code == 401


@pytest.mark.parametrize("value", [None, "", "   "])
def test_summary_disabled_without_configured_key(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    else:
        monkeypatch.setenv("INTERNAL_API_KEY", value)

    assert client.get("/summary").status_code == 503


def test_health_available_without_summary_key(monkeypatch):
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
