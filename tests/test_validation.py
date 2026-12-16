import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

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


@pytest.fixture
def empty_storage():
    storage.clear()
    yield
    storage.clear()


def test_description_at_limit_is_accepted(empty_storage):
    description = "я" * 2000
    response = client.post("/items", json={"title": "Заявка", "description": description})

    assert response.status_code == 201
    assert response.json()["description"] == description


def test_description_over_limit_is_rejected_without_saving(empty_storage):
    response = client.post("/items", json={"title": "Заявка", "description": "я" * 2001})

    assert response.status_code == 422
    assert response.json()["errors"] == [
        {"field": "description", "message": "Введений текст занадто довгий."}
    ]
    assert storage.list_all() == []


@pytest.mark.parametrize("fields", [{}, {"description": ""}])
def test_description_can_be_omitted_or_empty(empty_storage, fields):
    response = client.post("/items", json={"title": "Заявка", **fields})

    assert response.status_code == 201
    assert response.json()["description"] == ""
