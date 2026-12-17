import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def items():
    storage.clear()
    for payload in (
        {"title": "Ремонт ПРИНТЕРА", "status": "done"},
        {"title": "Монітор", "description": "Принтер працює"},
        {"title": "Новий принтер"},
    ):
        assert client.post("/items", json=payload).status_code == 201
    yield
    storage.clear()


def titles(**params):
    response = client.get("/items", params=params)
    assert response.status_code == 200
    return [item["title"] for item in response.json()]


def test_search_matches_substring_in_title_only():
    assert titles(q="ПрИнТеР") == ["Ремонт ПРИНТЕРА", "Новий принтер"]


def test_search_combines_with_status():
    assert titles(q="принтер", status="new") == ["Новий принтер"]


def test_empty_query_returns_unfiltered_list():
    assert titles(q="") == titles() == ["Ремонт ПРИНТЕРА", "Монітор", "Новий принтер"]


def test_search_without_matches():
    assert titles(q="сканер") == []


def test_search_preserves_descending_order():
    assert titles(q="принтер", sort="-created_at") == ["Новий принтер", "Ремонт ПРИНТЕРА"]
