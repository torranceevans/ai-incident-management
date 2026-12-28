"""PostgreSQL incident store, local lifecycle and typed read API."""

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Literal
from uuid import UUID

import psycopg
from fastapi import APIRouter, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict

from incident_intelligence.telemetry import Peer, Trace

router = APIRouter(prefix="/api/incidents", tags=["incidents"])
Status = Literal["open", "investigating", "resolved"]
Symptom = Literal["timeout", "http_error", "transport_error", "invalid_response", "latency"]
NEXT: dict[Status, Status] = {"open": "investigating", "investigating": "resolved"}


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Status


class Entry(Change):
    recorded_at: datetime


class Incident(BaseModel):
    id: UUID
    status: Status
    peer: Peer
    severity: Literal["high", "medium"]
    symptom: Symptom
    opened_at: datetime
    window_start: datetime
    occurrences: int


class Detail(Incident):
    timeline: list[Entry]
    evidence: list[Trace]


def connect() -> psycopg.Connection[dict[str, Any]]:
    directory = Path(
        os.getenv("INCIDENT_DB_DIR", str(Path(__file__).resolve().parents[2] / ".incident-db"))
    )
    if not directory.is_absolute():
        raise ValueError("Local socket directory required")
    return psycopg.connect(
        host=str(directory),
        port=5432,
        dbname="postgres",
        user="incident",
        connect_timeout=3,
        options="-c statement_timeout=5000 -c lock_timeout=3000",
        row_factory=dict_row,
    )


SELECT = """SELECT i.*, (SELECT count(*) FROM observation WHERE incident_id=i.id)
 AS occurrences FROM incident i """


@router.get("")
def listing() -> list[Incident]:
    with connect() as db:
        return [
            Incident.model_validate(r)
            for r in db.execute(SELECT + "ORDER BY opened_at DESC LIMIT 100")
        ]


@router.get("/{incident_id}")
def detail(incident_id: UUID) -> Detail:
    with connect() as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        row = db.execute(SELECT + "WHERE id=%s", (incident_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Unknown incident")
        history = db.execute(
            "SELECT status,recorded_at FROM transition WHERE incident_id=%s ORDER BY sequence",
            (incident_id,),
        ).fetchall()
        data = db.execute(
            "SELECT trace::text FROM observation WHERE incident_id=%s "
            "ORDER BY observed_at,correlation_id LIMIT 20",
            (incident_id,),
        )
        return Detail(
            **row,
            timeline=[Entry.model_validate(item) for item in history],
            evidence=[Trace.model_validate_json(item["trace"]) for item in data],
        )


@router.post("/{incident_id}/transition")
def transition(incident_id: UUID, change: Change) -> Detail:
    with connect() as db:
        row = db.execute(
            "SELECT status FROM incident WHERE id=%s FOR UPDATE", (incident_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404, "Unknown incident")
        if NEXT.get(row["status"]) != change.status:
            raise HTTPException(409, "Invalid lifecycle transition")
        db.execute("UPDATE incident SET status=%s WHERE id=%s", (change.status, incident_id))
        db.execute(
            "INSERT INTO transition(incident_id,status) VALUES(%s,%s)", (incident_id, change.status)
        )
    return detail(incident_id)
