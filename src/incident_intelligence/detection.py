"""Deterministic per-trace rules and atomic replay-safe ingestion."""

import argparse
from pathlib import Path
from time import perf_counter
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb
from pydantic import BaseModel

from incident_intelligence.incidents import Symptom, connect
from incident_intelligence.telemetry import Peer, Trace, read_run


class Alert(BaseModel):
    peer: Peer
    symptom: Symptom


def classify(trace: Trace) -> Alert | None:
    for s in trace.spans:
        if s.peer and s.event == "dependency_failed" and s.error_kind:
            return Alert(peer=s.peer, symptom=s.error_kind)
    for s in trace.spans:
        if s.peer and s.event == "dependency_completed" and (s.duration_ms or 0) >= 200:
            return Alert(peer=s.peer, symptom="latency")
    return None


def ingest(trace: Trace) -> UUID | None:
    with connect() as db:
        # Serialize duplicate deliveries of the same evidence before alert creation.
        db.execute("SELECT pg_advisory_xact_lock(%s)", (trace.cid.int % (2**63),))
        payload = Jsonb(trace.model_dump(mode="json"))
        old = db.execute(
            "SELECT incident_id,trace=%s AS matches FROM observation WHERE correlation_id=%s",
            (payload, trace.cid),
        ).fetchone()
        if old:
            if not old["matches"]:
                raise ValueError("Conflicting replay")
            return UUID(str(old["incident_id"])) if old["incident_id"] else None
        alert = classify(trace)
        incident_id = None
        at = trace.order.timestamp
        if alert:
            candidate = uuid4()
            row = db.execute(
                """INSERT INTO incident(id,peer,symptom,severity,status,window_start)
            VALUES(%s,%s,%s,%s,'open',%s)
            ON CONFLICT(peer,symptom,window_start) WHERE status <> 'resolved'
            DO UPDATE SET peer=excluded.peer RETURNING id""",
                (
                    candidate,
                    alert.peer,
                    alert.symptom,
                    "medium" if alert.symptom == "latency" else "high",
                    at.replace(second=0, microsecond=0),
                ),
            ).fetchone()
            assert row
            incident_id = UUID(str(row["id"]))
            if candidate == incident_id:
                db.execute(
                    "INSERT INTO transition(incident_id,status) VALUES(%s,'open')", (incident_id,)
                )
        db.execute(
            "INSERT INTO observation(correlation_id,incident_id,observed_at,trace) "
            "VALUES(%s,%s,%s,%s)",
            (trace.cid, incident_id, at, payload),
        )
        return incident_id


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    try:
        traces = read_run(parser.parse_args().run)
        for trace in traces:
            start = perf_counter()
            key = ingest(trace)
            print(trace.cid, key, round((perf_counter() - start) * 1000, 2), "ms")
    except (OSError, ValueError):
        parser.error("Invalid or incomplete evidence run")


if __name__ == "__main__":
    main()
