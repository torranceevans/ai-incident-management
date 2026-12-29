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
    at = datetime(2021, 1, 1, tzinfo=UTC)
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
        response = client.post(path, json={})
        assert response.status_code == 201
        report = response.json()
        assert report["audit"]["provider"] == "offline" and report["analysis"]["sources"]
        assert report["sources"]["K1"]["source"] == "availability"
        assert client.get(path + "/latest").json() == report
        monkeypatch.setenv("INCIDENT_LOCAL_MODEL", "invalid/cloud")
        assert client.post(path, json={}).status_code == 502
        assert client.get(path + "/latest").json() == report
    baseline = analyze(detail(key), rag=False)
    assert not baseline.sources and not baseline.analysis.sources


def test_model_request_isolation_and_rejected_report(monkeypatch: pytest.MonkeyPatch) -> None:
    """Inspect the real serialized request. Only the model transport is simulated."""
    import json

    import httpx

    from incident_intelligence import investigate, provider
    from incident_intelligence.knowledge import chunks, index_books

    assert os.environ.get("INCIDENT_TEST_DB") == "1"
    index_books()
    trace = sample(datetime(2022, 1, 1, tzinfo=UTC), uuid4())
    key = ingest(trace)
    path = f"/api/incidents/{key}/investigations"
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert str(request.url) == "http://127.0.0.1:11434/api/chat"
        body = json.loads(request.content)
        system, user = body["messages"]
        assert system == {"role": "system", "content": provider.SYSTEM}
        assert user["role"] == "user" and "tools" not in body
        data = provider.Context.model_validate_json(user["content"])
        assert data.observations == {
            "E1": (
                "2022-01-01T00:00:00+00:00 order dependency_failed inventory http_error 503 10.0ms"
            ),
            "E2": "2022-01-01T00:00:00+00:00 order request_completed /orders 502 11.0ms",
        }
        assert "K1" in data.knowledge
        assert set(data.knowledge.values()) <= {c.title + ". " + c.body for c in chunks()}
        answer, _ = provider.offline(data, "http_error", "inventory", "E1", None, False)
        if calls == 2:
            answer.hypotheses[0].support = ["E99"]
        return httpx.Response(
            200,
            json={
                "message": {"content": answer.model_dump_json()},
                "done": True,
                "prompt_eval_count": 200,
                "eval_count": 100,
            },
        )

    async def mock_model(
        context: provider.Context, model: str
    ) -> tuple[provider.Analysis, provider.Audit]:
        return await provider.local_model(context, model, httpx.MockTransport(respond))

    monkeypatch.setattr(investigate, "local_model", mock_model)
    monkeypatch.setenv("INCIDENT_LOCAL_MODEL", "mock")
    with TestClient(create_app()) as client:
        response = client.post(path, json={})
        assert response.status_code == 201
        report = response.json()
        assert report["audit"]["model"] == "mock"
        assert report["audit"]["input_tokens"] == 200
        assert client.post(path, json={}).status_code == 502
        assert client.get(path + "/latest").json() == report
        assert calls == 2


def test_live_projection_and_budget_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    from incident_intelligence import openai_provider
    from incident_intelligence.core.config import Settings
    from incident_intelligence.knowledge import index_books
    from incident_intelligence.provider import Analysis, Audit, Context

    assert os.environ.get("INCIDENT_TEST_DB") == "1"
    index_books()
    trace = sample(datetime(2023, 1, 1, tzinfo=UTC), uuid4())
    failed, order = trace.spans
    start = failed.model_copy(
        update={
            "event": "dependency_started",
            "level": "info",
            "duration_ms": None,
            "error_kind": None,
            "downstream_status_code": None,
        }
    )
    other = start.model_copy(
        update={
            "peer": "payment",
            "event": "dependency_completed",
            "duration_ms": 5.0,
            "status_code": 200,
        }
    )
    key = ingest(Trace(spans=(other, start, failed, order)))
    path = f"/api/incidents/{key}/investigations"
    monkeypatch.setenv("INCIDENT_PROVIDER", "live")

    async def exhausted(context: Context, settings: Settings) -> tuple[Analysis, Audit]:
        assert set(context.observations) == {"E3", "E4"}
        assert set(context.knowledge) == {"K1"}
        raise openai_provider.BudgetExceeded("Test cap")

    monkeypatch.setattr(openai_provider, "responses", exhausted)
    with TestClient(create_app()) as client:
        assert client.get("/api/investigation-mode").json() == "openai"
        assert client.post(path, json={}).status_code == 429
        assert client.get(path + "/latest").json() is None
        monkeypatch.setenv("INCIDENT_PROVIDER", "unknown")
        assert client.post(path, json={}).status_code == 502
