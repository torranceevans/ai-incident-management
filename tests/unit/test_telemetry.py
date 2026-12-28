import json
from pathlib import Path
from uuid import uuid4

import pytest

from incident_intelligence.telemetry import read_run


def test_stream_limits_and_projection(tmp_path: Path) -> None:
    row = dict(
        timestamp="2026-01-01T04:00:00+04:00",
        service="order",
        event="request_completed",
        level="info",
        correlation_id=str(uuid4()),
        request_id=str(uuid4()),
        operation="/orders",
        method="POST",
        duration_ms=1,
        status_code=201,
    )
    for name in ["inventory", "payment"]:
        (tmp_path / f"{name}.jsonl").touch()
    log = tmp_path / "order.jsonl"
    log.write_text(json.dumps(row) + "\n")
    (tmp_path / "ground_truth.json").write_text("invalid")
    (trace,) = read_run(tmp_path)
    assert trace.order.timestamp.hour == 0
    assert trace.metrics() == {"request.order": 1}
    invalid: list[dict[str, object]] = [
        dict(timestamp="2026-01-01"),
        dict(duration_ms=-2),
        dict(payload="x"),
        dict(service="inventory"),
        dict(event="unrecognized"),
    ]
    for bad in invalid:
        log.write_text(json.dumps({**row, **bad}) + "\n")
        with pytest.raises(ValueError):
            read_run(tmp_path)
    log.write_text(json.dumps(row))
    with pytest.raises(ValueError):
        read_run(tmp_path)
    log.unlink()
    log.symlink_to(tmp_path / "payment.jsonl")
    with pytest.raises(OSError):
        read_run(tmp_path)
