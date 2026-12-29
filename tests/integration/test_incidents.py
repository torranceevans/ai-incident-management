import os
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from incident_intelligence.detection import ingest
from incident_intelligence.incidents import connect
from incident_intelligence.main import create_app
from incident_intelligence.telemetry import Span, Trace


def sample(at: datetime, cid: UUID, failed: bool = True) -> Trace:
    rid = uuid4()
    dep = Span(
        timestamp=at,
        correlation_id=cid,
        request_id=rid,
        level="error" if failed else "info",
        service="order",
        event="dependency_failed" if failed else "dependency_completed",
        peer="inventory",
        error_kind="http_error" if failed else None,
        downstream_status_code=503 if failed else None,
        status_code=None if failed else 200,
        duration_ms=10,
    )
    order = Span(
        timestamp=at,
        service="order",
        request_id=rid,
        correlation_id=cid,
        level="info",
        event="request_completed",
        status_code=502 if failed else 201,
        method="POST",
        operation="/orders",
        duration_ms=11,
    )
    return Trace(spans=(dep, order))


def test_persistence_and_lifecycle() -> None:
    assert os.environ.get("INCIDENT_TEST_DB") == "1", (
        "Use scripts/verify.sh for isolated PostgreSQL"
    )
    at = datetime.now(UTC).replace(second=0, microsecond=0)
    assert ingest(sample(at, uuid4(), False)) is None
    trace = sample(at, uuid4())
    key = ingest(trace)
    assert key and ingest(trace) == key
    with pytest.raises(ValueError):
        ingest(sample(at, trace.cid, False))
    assert ingest(sample(at + timedelta(seconds=10), uuid4())) == key
    assert ingest(sample(at + timedelta(minutes=1), uuid4())) != key
    with pytest.raises(psycopg.errors.RaiseException), connect() as db:
        db.execute("DELETE FROM observation WHERE correlation_id=%s", (trace.cid,))
    path = f"/api/incidents/{key}"
    with TestClient(create_app()) as client:
        assert client.get(f"/api/incidents/{uuid4()}").status_code == 404
        assert client.get(path).json()["occurrences"] == 2
        assert client.post(path + "/transition", json={"status": "resolved"}).status_code == 409
        for state in ["investigating", "resolved"]:
            assert client.post(path + "/transition", json={"status": state}).status_code == 200
        assert client.post(path + "/transition", json={"status": "open"}).status_code == 409
    with TestClient(create_app()) as client:
        data = client.get(path).json()
        assert [r["status"] for r in data["timeline"]] == ["open", "investigating", "resolved"]
        assert data["evidence"][0]["spans"][0]["correlation_id"] == str(trace.cid)
        assert client.get("/api/incidents").status_code == 200
    assert ingest(trace) == key
    assert ingest(sample(at, uuid4())) != key


def test_stored_investigation(monkeypatch: pytest.MonkeyPatch) -> None:
    from incident_intelligence.incidents import detail
    from incident_intelligence.investigate import analyze
    from incident_intelligence.knowledge import index_books

    monkeypatch.delenv("INCIDENT_LOCAL_MODEL", raising=False)
    assert os.environ.get("INCIDENT_TEST_DB") == "1"
    at = datetime(2020, 1, 1, tzinfo=UTC)
    key = ingest(sample(at, uuid4()))
    assert key
    path = f"/api/incidents/{key}/investigations"
    with connect() as db:
        db.execute("DELETE FROM runbook_chunk")
    assert not analyze(detail(key)).sources
    index_books()
    with TestClient(create_app()) as client:
        assert client.get(path + "/latest").json() is None
        response = client.post(path)
        assert response.status_code == 201
        report = response.json()
        assert report["audit"]["provider"] == "offline" and report["analysis"]["sources"]
        assert report["sources"]["K1"]["source"] == "availability"
        assert client.get(path + "/latest").json() == report
        monkeypatch.setenv("INCIDENT_LOCAL_MODEL", "invalid/cloud")
        assert client.post(path).status_code == 502
        assert client.get(path + "/latest").json() == report
    baseline = analyze(detail(key), rag=False)
    assert not baseline.sources and not baseline.analysis.sources
