"""Bounded context construction, validated investigation and durable audit."""

import asyncio
import os
import sqlite3
from datetime import UTC, datetime
from time import perf_counter
from uuid import UUID, uuid4

import httpx
from fastapi import APIRouter, HTTPException
from psycopg.types.json import Jsonb
from pydantic import BaseModel

from incident_intelligence import openai_provider
from incident_intelligence.core.config import Settings
from incident_intelligence.core.openai_key import CredentialError
from incident_intelligence.incidents import Detail, connect, detail
from incident_intelligence.knowledge import Chunk, retrieve
from incident_intelligence.provider import Analysis, Audit, Context, local_model, offline, validate
from incident_intelligence.telemetry import Span

router = APIRouter(prefix="/api/incidents", tags=["investigation"])


class Report(BaseModel):
    id: UUID
    incident_id: UUID
    created_at: datetime
    correlation_id: UUID
    evidence: dict[str, Span]
    sources: dict[str, Chunk]
    analysis: Analysis
    audit: Audit
    retrieval: bool
    elapsed_ms: float


def describe(s: Span) -> str:
    fields = [
        s.timestamp.isoformat(),
        s.service,
        s.event,
        s.peer or s.operation,
        s.error_kind,
        s.status_code or s.downstream_status_code,
        f"{s.duration_ms}ms" if s.duration_ms is not None else None,
    ]
    return " ".join(str(x) for x in fields if x is not None)


def prepare(
    incident: Detail, rag: bool, *, live: bool = False
) -> tuple[dict[str, Span], dict[str, Chunk], Context]:
    trace = incident.evidence[0]
    evidence = {f"E{i}": s for i, s in enumerate(trace.spans, 1)}
    books = retrieve(f"{incident.peer} {incident.symptom.replace('_', ' ')}") if rag else []
    observations = evidence
    if live:
        # Keep the full trace locally. Only completed, relevant spans may be cited by OpenAI.
        observations = {
            k: s
            for k, s in evidence.items()
            if s.duration_ms is not None
            and (s.peer == incident.peer or s.service == incident.peer or s.operation == "/orders")
        }
        books = books[:1]
    sources = {f"K{i}": c for i, c in enumerate(books, 1)}
    descriptions = {k: describe(s) for k, s in observations.items()}
    if live:
        for ref, span in observations.items():
            if span.service == incident.peer:
                delta = (span.timestamp - trace.order.timestamp).total_seconds()
                if delta != 0:
                    when = "before" if delta < 0 else "after"
                    descriptions[ref] += f" (handler completed {when} order completion)"
    context = Context(
        observations=descriptions,
        knowledge={k: c.title + ". " + c.body for k, c in sources.items()},
    )
    if len(context.model_dump_json().encode()) > 3500:
        raise ValueError("Context too large")
    return evidence, sources, context


def provider_mode() -> str:
    default = "ollama" if os.getenv("INCIDENT_LOCAL_MODEL") else "offline"
    mode = os.getenv("INCIDENT_PROVIDER", default)
    if mode in ("live", "openai"):
        return "openai"
    if mode == "offline" or (mode == "ollama" and os.getenv("INCIDENT_LOCAL_MODEL")):
        return mode
    return "unavailable"


def analyze(
    incident: Detail, rag: bool = True, model: str | None = None, *, live: bool = False
) -> Report:
    start = perf_counter()
    evidence, sources, context = prepare(incident, rag, live=live)
    signal = next(
        k for k, s in evidence.items() if s.peer == incident.peer and s.duration_ms is not None
    )
    handler = next((k for k, s in evidence.items() if s.service == incident.peer), None)
    if live:
        answer, audit = asyncio.run(openai_provider.responses(context, Settings()))
    elif model:
        answer, audit = asyncio.run(local_model(context, model))
    else:
        contrary = False
        if handler:
            span = evidence[handler]
            if incident.symptom in ("latency", "timeout"):
                contrary = (span.duration_ms or 0) < (200 if incident.symptom == "latency" else 750)
            elif incident.symptom == "http_error":
                contrary = span.status_code != evidence[signal].downstream_status_code
        answer, audit = offline(context, incident.symptom, incident.peer, signal, handler, contrary)
    validate(answer, context)
    return Report(
        id=uuid4(),
        incident_id=incident.id,
        created_at=datetime.now(UTC),
        correlation_id=incident.evidence[0].cid,
        evidence=evidence,
        sources=sources,
        audit=audit,
        analysis=answer,
        retrieval=rag,
        elapsed_ms=round((perf_counter() - start) * 1000, 2),
    )


@router.post("/{incident_id}/investigations", status_code=201)
def investigate(incident_id: UUID) -> Report:
    incident = detail(incident_id)
    try:
        mode = provider_mode()
        if mode == "unavailable":
            raise ValueError("Unknown provider")
        result = analyze(
            incident,
            model=os.getenv("INCIDENT_LOCAL_MODEL") if mode == "ollama" else None,
            live=mode == "openai",
        )
    except openai_provider.BudgetExceeded as exc:
        raise HTTPException(429, "Local investigation budget exhausted") from exc
    except (
        ValueError,
        httpx.HTTPError,
        TimeoutError,
        CredentialError,
        openai_provider.ProviderError,
        OSError,
        sqlite3.Error,
    ) as exc:
        raise HTTPException(502, "Investigation failed validation or provider unavailable") from exc
    with connect() as db:
        db.execute(
            "INSERT INTO investigation(id,incident_id,report) VALUES (%s,%s,%s)",
            (result.id, incident_id, Jsonb(result.model_dump(mode="json"))),
        )
    return result


@router.get("/{incident_id}/investigations/latest")
def latest(incident_id: UUID) -> Report | None:
    with connect() as db:
        row = db.execute(
            """SELECT report::text FROM investigation
        WHERE incident_id=%s ORDER BY created_at DESC LIMIT 1""",
            (incident_id,),
        ).fetchone()
        return Report.model_validate_json(row["report"]) if row else None
