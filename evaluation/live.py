"""Paid paired evaluation on a new local synthetic database. Explicit opt-in only."""

import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from incident_intelligence.demo import scenarios
from incident_intelligence.detection import ingest
from incident_intelligence.incidents import detail
from incident_intelligence.investigate import analyze, investigate, latest, prepare
from incident_intelligence.knowledge import index_books
from incident_intelligence.openai_provider import ProviderError
from incident_intelligence.provider import validate

# Evaluator metadata only. It must never be passed to analyze() or included in context.
EXPECTED = (
    (201, None, None),
    (502, "http_error", "availability"),
    (504, "timeout", "deadline"),
    (502, "invalid_response", "schema"),
    (201, "latency", "latency"),
)


def evaluate() -> None:
    index_books()
    for i, ((status, trace), (expected, symptom, book)) in enumerate(
        zip(scenarios(), EXPECTED, strict=True)
    ):
        start = perf_counter()
        key = ingest(trace)
        ms = round((perf_counter() - start) * 1000, 2)
        print(f"S0{i} HTTP {status} ingest {ms} ms alert {bool(key)}", flush=True)
        assert expected == status and ingest(trace) == key
        if not symptom:
            assert key is None
            continue
        assert key is not None
        incident = detail(key)
        assert incident.symptom == symptom and incident.evidence == [trace]
        for rag in (False, True):
            for live in (False, True):
                evidence, sources, context = prepare(incident, rag, live=live)
                if live:
                    print("Observations", context.model_dump_json(), flush=True)
                if live and rag:
                    report = investigate(key)
                    assert report == latest(key)
                else:
                    report = analyze(incident, rag=rag, live=live)
                assert report.audit.provider == ("openai" if live else "offline")
                assert report.evidence == evidence and report.sources == sources
                result = report.analysis
                print(
                    "Report",
                    i,
                    rag,
                    report.elapsed_ms,
                    report.audit.model_dump_json(),
                    result.model_dump_json(),
                    flush=True,
                )
                validate(result, context)
                forged = result.model_copy(deep=True)
                forged.hypotheses[0].support.append("E99")
                try:
                    validate(forged, context)
                except ValueError:
                    pass
                else:
                    raise AssertionError("False support accepted")
                if rag:
                    assert book in [sources[k].source for k in result.sources]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paid", action="store_true", required=True)
    parser.parse_args()
    if not __debug__:
        raise SystemExit("Evaluation requires assertions")
    os.environ["INCIDENT_PROVIDER"] = "live"
    script = Path(__file__).resolve().parents[1] / "scripts/db.sh"
    with TemporaryDirectory() as work:
        os.environ["INCIDENT_DB_DIR"] = work + "/db"
        try:
            subprocess.run([script, "start"], check=True)
            evaluate()
            print("Paired checks passed. Review semantic support and ranking separately.")
        finally:
            subprocess.run([script, "stop"], check=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        cause = exc.__cause__ or exc
        raise SystemExit(
            str(cause) if isinstance(cause, ProviderError) else type(cause).__name__
        ) from None
