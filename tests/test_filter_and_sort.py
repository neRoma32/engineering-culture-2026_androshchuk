from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_filter_and_sort():
    storage.clear()

    try:
        client.post("/items", json={"title": "Printer", "status": "new"})
        client.post("/items", json={"title": "Internet", "status": "done"})
        client.post("/items", json={"title": "Software", "status": "done"})

        response = client.get("/items")
        assert response.status_code == 200
        assert len(response.json()) == 3

        response = client.get("/items?status=done&sort=-created_at")
        assert response.status_code == 200

        items = response.json()

        assert len(items) == 2
        assert all(item["status"] == "done" for item in items)

        dates = [item["created_at"] for item in items]
        assert dates == sorted(dates, reverse=True)

        assert client.get("/items?status=wrong").status_code == 422
    finally:
        storage.clear()
