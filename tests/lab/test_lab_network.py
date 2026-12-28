"""Real network integration: separate Uvicorn subprocesses, not mocked HTTP."""

import json
import os
import socket
from collections.abc import Iterator
from pathlib import Path
from time import monotonic, sleep
from typing import NamedTuple
from uuid import UUID, uuid4

import httpx
import pytest

from incident_intelligence.lab.control import reset, set_mode
from incident_intelligence.lab.evidence import CORRELATION_HEADER, REQUEST_HEADER
from incident_intelligence.lab.run import Ports, check_ports, running_lab, url

BODY = {"sku": "LAB-WIDGET", "quantity": 2}


class Lab(NamedTuple):
    ports: Ports
    controls: Path
    evidence: Path


@pytest.fixture
def ports() -> Ports:
    sockets = [socket.socket() for _ in range(3)]
    try:
        for sock in sockets:
            sock.bind(("127.0.0.1", 0))
        return Ports(
            sockets[0].getsockname()[1],
            sockets[1].getsockname()[1],
            sockets[2].getsockname()[1],
        )
    finally:
        for sock in sockets:
            sock.close()


@pytest.mark.skipif(os.name != "posix", reason="POSIX address reuse semantics")
def test_port_check_after_shutdown(ports: Ports) -> None:
    address = ("127.0.0.1", ports.order)
    with socket.create_server(address) as listener:
        with pytest.raises(OSError):
            check_ports(ports)
        # The server closes first, leaving its old connection in TIME_WAIT.
        with socket.create_connection(address, timeout=2) as client:
            connection, _ = listener.accept()
            connection.close()
            assert client.recv(1) == b""
    check_ports(ports)


@pytest.fixture
def lab(tmp_path: Path, ports: Ports) -> Iterator[Lab]:
    controls, evidence = tmp_path / "controls", tmp_path / "evidence"
    with running_lab(ports, controls, evidence) as processes:
        assert len({p.pid for p in processes.values()}) == 3
        yield Lab(ports, controls, evidence)


def submit(lab: Lab, body: dict[str, str | int] | None = None) -> httpx.Response:
    with httpx.Client(timeout=4, trust_env=False) as client:
        return client.post(url(lab.ports.order) + "/orders", json=BODY if body is None else body)


def events(lab: Lab, service: str, cid: str) -> list[dict[str, object]]:
    # Ignore a possible final partial line while another request is writing.
    raw = (lab.evidence / f"{service}.jsonl").read_text(encoding="utf-8")
    result: list[dict[str, object]] = []
    for line in raw.splitlines(keepends=True):
        if line.endswith("\n"):
            item = json.loads(line)
            if item.get("correlation_id") == cid:
                result.append(item)
    return result


def completed(lab: Lab, service: str, cid: str) -> dict[str, object]:
    end = monotonic() + 3
    while monotonic() < end:
        for event in events(lab, service, cid):
            if event["event"] == "request_completed":
                return event
        sleep(0.025)
    pytest.fail(f"Missing completion for {service}, {cid}")


def check_healthy(lab: Lab) -> str:
    response = submit(lab)
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "accepted"
    assert UUID(response.json()["order_id"]).version == 4
    cid = response.headers[CORRELATION_HEADER]
    assert UUID(cid).version == 4
    rows = [completed(lab, service, cid) for service in ("order", "inventory", "payment")]
    assert [row["status_code"] for row in rows] == [201, 200, 200]
    assert len({str(row["request_id"]) for row in rows}) == 3
    assert rows[0]["request_id"] == response.headers[REQUEST_HEADER]
    assert [row["operation"] for row in rows] == ["/orders", "/availability", "/authorize"]
    assert all(row["correlation_id"] == cid for row in rows)
    return cid


def test_healthy_and_business_rejection(lab: Lab) -> None:
    first = check_healthy(lab)
    second = check_healthy(lab)
    assert first != second
    response = submit(lab, {"sku": "UNKNOWN", "quantity": 2})
    assert response.status_code == 409
    cid = response.headers[CORRELATION_HEADER]
    assert completed(lab, "inventory", cid)["status_code"] == 200
    assert events(lab, "payment", cid) == []
    invalid = submit(lab, {"sku": "LAB-WIDGET", "quantity": 0})
    assert invalid.status_code == 422
    assert invalid.json() == {"detail": "Invalid request"}
    assert events(lab, "inventory", invalid.headers[CORRELATION_HEADER]) == []
    with httpx.Client(timeout=4, trust_env=False) as client:
        supplied = str(uuid4())
        result = client.post(
            url(lab.ports.order) + "/orders", json=BODY, headers={CORRELATION_HEADER: supplied}
        )
        assert result.headers[CORRELATION_HEADER] != supplied


@pytest.mark.parametrize(
    ("service", "mode", "expected", "downstream_status", "error_kind"),
    [
        ("inventory", "unavailable", 502, 503, "http_error"),
        ("payment", "timeout", 504, 200, "timeout"),
        ("payment", "malformed", 502, 200, "invalid_response"),
        ("inventory", "slow", 201, 200, None),
    ],
)
def test_failure_and_recovery(
    lab: Lab, service: str, mode: str, expected: int, downstream_status: int, error_kind: str | None
) -> None:
    check_healthy(lab)
    set_mode(lab.controls, service, mode)
    response = submit(lab)
    assert response.status_code == expected, response.text
    cid = response.headers[CORRELATION_HEADER]
    order_event = completed(lab, "order", cid)
    downstream = completed(lab, service, cid)
    assert order_event["status_code"] == expected
    assert downstream["status_code"] == downstream_status
    peer_events = [e for e in events(lab, "order", cid) if e.get("peer") == service]
    assert len(peer_events) == 2  # one attempt, no automatic retry
    assert peer_events[0]["event"] == "dependency_started"
    final = peer_events[1]
    if error_kind is None:
        assert final["event"] == "dependency_completed"
        assert isinstance(final["duration_ms"], (int, float))
        assert final["duration_ms"] >= 200
        assert completed(lab, "payment", cid)["status_code"] == 200
    else:
        assert final["event"] == "dependency_failed"
        assert final["error_kind"] == error_kind
        assert response.json() == {"detail": "Dependency request failed"}
        if error_kind == "timeout":
            assert isinstance(final["duration_ms"], (int, float))
            assert final["duration_ms"] >= 600
            assert "downstream_status_code" not in final
        else:
            assert final["downstream_status_code"] == downstream_status
    if service == "inventory" and expected != 201:
        assert events(lab, "payment", cid) == []
    if service == "payment":
        assert completed(lab, "inventory", cid)["status_code"] == 200
    for name in ("order", "inventory", "payment"):
        for event in events(lab, name, cid):
            assert not {"mode", "scenario", "root_cause", "payload"}.intersection(event)
    reset(lab.controls)
    recovered = check_healthy(lab)
    assert recovered != cid
    from incident_intelligence.detection import classify
    from incident_intelligence.telemetry import read_run

    rows = read_run(lab.evidence)
    assert len(rows) == 3
    for trace in rows:
        detected = classify(trace)
        if str(trace.cid) == cid:
            assert detected and detected.peer == service
            assert detected.symptom == (error_kind or "latency")
        else:
            assert detected is None
    print(
        f"verified {service}/{mode}: HTTP {expected}, downstream {downstream_status}, "
        f"dependency_ms={final['duration_ms']}, order_ms={order_event['duration_ms']}, "
        "recovered HTTP 201",
        flush=True,
    )


def test_trace_projection(lab: Lab) -> None:
    from incident_intelligence.telemetry import read_run

    cid = check_healthy(lab)
    (trace,) = read_run(lab.evidence)
    assert str(trace.cid) == cid
    assert {s.service for s in trace.spans} == {"order", "payment", "inventory"}
    assert len(trace.metrics()) == 5
