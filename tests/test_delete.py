from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_item():
    storage.clear()

    created = client.post("/items", json={"title": "Не працює принтер"})
    item_id = created.json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_delete_item_twice():
    storage.clear()

    created = client.post("/items", json={"title": "Проблема з програмою"})
    item_id = created.json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404
