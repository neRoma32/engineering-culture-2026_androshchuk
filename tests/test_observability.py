import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.observability import Metrics, events, handler
from app.storage import storage


@pytest.fixture
def output(monkeypatch):
    stream = StringIO()
    monkeypatch.setattr(handler, "stream", stream)
    monkeypatch.setattr(events, "level", logging.INFO)
    monkeypatch.setattr("app.main.request_metrics", Metrics())
    storage.clear()
    yield stream
    storage.clear()


def test_request_log_and_correlation(output):
    client = TestClient(app)
    created = client.post(
        "/items?debug=private-query",
        headers={"Authorization": "private-header"},
        json={"title": "private-title", "description": "private-description"},
    )
    invalid = client.post("/items", json={"title": ""})
    assert created.status_code == 201
    assert invalid.status_code == 422
    assert "private-" not in output.getvalue()
    item, success, failure = map(json.loads, output.getvalue().splitlines())
    assert item["event"] == "item.created"
    assert item["request_id"] == success["request_id"]
    assert success["request_id"] != failure["request_id"]
    for row, response, level in [(success, created, "info"), (failure, invalid, "warning")]:
        assert row["request_id"] == response.headers["X-Request-ID"]
        assert datetime.fromisoformat(row["ts"]).utcoffset() == timedelta(0)
        assert row["event"] == "request"
        assert row["method"] == "POST"
        assert row["path"] == "/items"
        assert row["level"] == level
        assert row["status"] == response.status_code
        assert row["duration_ms"] >= 0


def test_metrics_count_completed_requests(output):
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.get("/items/42").status_code == 404
    result = client.get("/metrics").json()
    assert result["requests_total"] == 2
    assert result["status_codes"] == {"200": 1, "404": 1}
    assert result["errors_total"] == 0
    assert result["duration_ms_p95"] >= 0
    assert client.get("/metrics").json()["requests_total"] == 3


def test_unhandled_exception(output, monkeypatch):
    def fail():
        raise RuntimeError("private-detail")

    monkeypatch.setattr(storage, "list_all", fail)
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/items")
    assert response.status_code == 500
    assert "private-detail" not in output.getvalue()
    row = json.loads(output.getvalue())
    assert row["event"] == "request"
    assert row["request_id"] == response.headers["X-Request-ID"]
    assert row["exception"] == "RuntimeError"
    assert row["level"] == "error"
    assert row["status"] == 500
    result = client.get("/metrics").json()
    assert result["errors_total"] == 1
    assert result["status_codes"] == {"500": 1}
    with pytest.raises(RuntimeError):
        TestClient(app).get("/items")


def test_parallel_counts_and_percentile():
    metrics = Metrics()
    assert metrics.snapshot()["duration_ms_p95"] == 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda n: metrics.record(503 if n % 5 == 0 else 200, n), range(1, 101)))
    assert metrics.snapshot() == {
        "requests_total": 100,
        "errors_total": 20,
        "status_codes": {200: 80, 503: 20},
        "duration_ms_p95": 95,
    }
