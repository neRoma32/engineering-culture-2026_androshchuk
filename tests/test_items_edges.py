from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_item_accepts_a_200_character_title():
    storage.clear()
    title = "А" * 200
    try:
        response = client.post("/items", json={"title": title})

        assert response.status_code == 201
        assert response.json()["title"] == title
    finally:
        storage.clear()


def test_get_item_rejects_a_nonnumeric_id():
    storage.clear()

    response = client.get("/items/abc")

    assert response.status_code == 422
    assert response.json()["errors"] == [
        {"field": "item_id", "message": "Потрібно ввести ціле число."}
    ]
