import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.mark.parametrize(
    "payload, field",
    [
        ({"title": ""}, "title"),
        ({}, "title"),
        ({"title": "Тестова заявка", "status": "wrong"}, "status"),
        ({"title": "a" * 201}, "title"),
    ],
)
def test_validation_error(payload, field):
    response = client.post("/items", json=payload)

    assert response.status_code == 422

    data = response.json()

    assert "errors" in data
    assert isinstance(data["errors"], list)
    assert len(data["errors"]) > 0

    error = data["errors"][0]

    assert error["field"] == field
    assert isinstance(error["message"], str)
    assert error["message"] != ""
