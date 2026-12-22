import json
from collections.abc import Iterator
from importlib.metadata import version
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from incident_intelligence.core.config import Settings
from incident_intelligence.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app(Settings(environment="test", log_level="INFO"))) as c:
        yield c


def test_health_contract(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "ai-incident-management",
        "version": version("ai-incident-management"),
    }
    assert UUID(response.headers["X-Request-ID"]).version == 4


def test_request_ids_are_generated(client: TestClient) -> None:
    first = client.get("/health", headers={"X-Request-ID": "untrusted"})
    second = client.get("/health")
    assert first.headers["X-Request-ID"] != "untrusted"
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_missing_route(client: TestClient) -> None:
    response = client.get("/not-found")
    assert response.status_code == 404
    assert "X-Request-ID" in response.headers


def test_openapi_contract(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/health" in response.json()["paths"]


def test_production_docs_disabled() -> None:
    with TestClient(create_app(Settings(environment="production"))) as client:
        assert client.get("/docs").status_code == 404
        assert client.get("/openapi.json").status_code == 404


def test_unexpected_exception_does_not_expose_details(capsys: pytest.CaptureFixture[str]) -> None:
    app = create_app(Settings(environment="test", log_level="INFO"))

    @app.get("/test-failure")
    async def fail() -> None:
        raise RuntimeError("private-test-marker")

    with TestClient(app) as client:
        response = client.get("/test-failure")
    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error",
        "request_id": response.headers["X-Request-ID"],
    }
    output = capsys.readouterr().out
    assert "private-test-marker" not in output
    events = [json.loads(line) for line in output.splitlines()]
    failed = next(event for event in events if event["event"] == "request_failed")
    assert failed["request_id"] == response.headers["X-Request-ID"]
    assert failed["error_type"] == "RuntimeError"


def test_structured_request_log(client: TestClient, capsys: pytest.CaptureFixture[str]) -> None:
    response = client.get("/health?secret=private-test-marker")
    output = capsys.readouterr().out
    assert "private-test-marker" not in output
    events = [json.loads(line) for line in output.splitlines()]
    event = next(event for event in events if event["event"] == "request_completed")
    assert event["request_id"] == response.headers["X-Request-ID"]
    assert event["status_code"] == 200
    assert event["duration_ms"] >= 0
