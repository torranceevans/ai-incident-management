"""Only this evaluator reads labels. Analysis receives persisted observations only."""

import json
import os
from pathlib import Path
from time import perf_counter

import pytest

from incident_intelligence.demo import scenarios
from incident_intelligence.detection import ingest
from incident_intelligence.incidents import detail
from incident_intelligence.investigate import analyze
from incident_intelligence.knowledge import index_books
from incident_intelligence.provider import Context, validate

# Mechanism keywords describe the observable portion of each hidden cause.
EXPECT = {
    "S01": ("availability", "unavailability"),
    "S02": ("deadline", "delayed processing"),
    "S03": ("schema", "malformed"),
    "S04": ("latency", "slow handler"),
}


def test_offline_gate() -> None:
    assert os.getenv("INCIDENT_TEST_DB") == "1"
    index_books()
    path = Path(__file__).resolve().parents[2] / "evaluation/s02/ground_truth.json"
    cases = json.loads(path.read_bytes())["scenarios"]
    rows = []
    for case, (status, trace) in zip(cases, scenarios(), strict=True):
        label = case["id"]
        assert status == case["expected_order_status"]
        start = perf_counter()
        key = ingest(trace)
        elapsed = round((perf_counter() - start) * 1000, 2)
        assert ingest(trace) == key
        if label == "S00":
            assert key is None
            rows.append(dict(case=label, alert=False, ingest_ms=elapsed))
            continue
        assert key is not None
        incident = detail(key)
        assert trace in incident.evidence
        # Evaluate this occurrence even when the browser demo shares its UTC window.
        incident = incident.model_copy(update={"evidence": [trace]})
        assert incident.peer in case["affected_services"]
        book, term = EXPECT[label]
        for rag in [False, True]:
            report = analyze(incident, rag)
            a = report.analysis
            assert report.audit.provider == "offline"
            assert report.correlation_id == trace.cid
            real = {f"E{i}": s for i, s in enumerate(trace.spans, 1)}
            assert report.evidence == real
            assert all(real[k] in trace.spans for k in a.facts)
            assert all(
                real[k].peer == incident.peer or real[k].service == incident.peer
                for h in a.hypotheses
                for k in h.support
            )
            assert all(k in real for h in a.hypotheses for k in h.contradictions)
            rank = next(i for i, h in enumerate(a.hypotheses, 1) if term in h.explanation.lower())
            assert rank <= 3
            if rag:
                assert book in [report.sources[k].source for k in a.sources]
            else:
                assert not a.sources and not report.sources
            forged = a.model_copy(deep=True)
            forged.hypotheses[0].support.append("E99")
            with pytest.raises(ValueError):
                validate(
                    forged,
                    Context(
                        observations=dict.fromkeys(real, "observed"),
                        knowledge=dict.fromkeys(report.sources, "retrieved"),
                    ),
                )
            rows.append(
                dict(
                    case=label,
                    mode="offline",
                    rag=rag,
                    rank=rank,
                    refs=len(a.facts),
                    ingest_ms=elapsed,
                    analysis_ms=report.elapsed_ms,
                    cited=len(a.sources),
                )
            )
    print("EVALUATION", json.dumps(rows))
