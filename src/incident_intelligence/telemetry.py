"""Bounded projection of the three lab streams. No arbitrary log fields survive."""

import os
import stat
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    UUID4,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

Service = Literal["order", "inventory", "payment"]
Peer = Literal["inventory", "payment"]
Status = Annotated[int, Field(ge=100, le=599)]
ROUTES = {"order": "/orders", "inventory": "/availability", "payment": "/authorize"}
MAX_BYTES = 2 * 1024 * 1024


class Span(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, allow_inf_nan=False)
    timestamp: AwareDatetime
    service: Service
    level: Literal["info", "error"]
    event: Literal[
        "request_completed", "dependency_started", "dependency_completed", "dependency_failed"
    ]
    correlation_id: UUID4
    request_id: UUID4
    operation: Literal["/orders", "/availability", "/authorize", "/health", "unmatched"] | None = (
        None
    )
    method: Literal["GET", "POST"] | None = None
    peer: Peer | None = None
    status_code: Status | None = None
    downstream_status_code: Status | None = None
    duration_ms: float | None = Field(None, ge=0, le=60000)
    error_kind: Literal["http_error", "timeout", "invalid_response", "transport_error"] | None = (
        None
    )

    @field_validator("timestamp")
    @classmethod
    def utc(cls, value: datetime) -> datetime:
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def shape(self) -> "Span":
        if self.event == "request_completed":
            if (
                self.operation not in (ROUTES[self.service], "/health", "unmatched")
                or self.method is None
                or self.peer
                or self.status_code is None
            ):
                raise ValueError("Invalid HTTP observation")
        elif self.service != "order" or not self.peer or self.operation or self.method:
            raise ValueError("Invalid dependency")
        if (self.duration_ms is None) != (self.event == "dependency_started"):
            raise ValueError("Invalid duration")
        failed = self.event == "dependency_failed"
        if failed != bool(self.error_kind) or failed != (self.level == "error"):
            raise ValueError("Invalid classification")
        if self.event == "dependency_completed" and self.status_code is None:
            raise ValueError("Missing status")
        if (
            self.event in {"dependency_started", "dependency_failed"}
            and self.status_code is not None
        ) or (not failed and self.downstream_status_code is not None):
            raise ValueError("Unexpected status")
        return self


class Trace(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    spans: tuple[Span, ...] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def correlate(self) -> "Trace":
        if len({s.correlation_id for s in self.spans}) != 1:
            raise ValueError("Mixed correlations")
        seen = set()
        ids: dict[str, UUID] = {}
        for span in self.spans:
            key = (span.service, span.event, span.peer)
            if key in seen or ids.setdefault(span.service, span.request_id) != span.request_id:
                raise ValueError("Ambiguous observation")
            seen.add(key)
        if len(set(ids.values())) != len(ids) or ("order", "request_completed", None) not in seen:
            raise ValueError("Missing order or repeated request ID")
        return self

    @property
    def cid(self) -> UUID:
        return self.spans[0].correlation_id

    @property
    def order(self) -> Span:
        return next(
            s for s in self.spans if s.service == "order" and s.event == "request_completed"
        )

    def metrics(self) -> dict[str, float]:
        # At most three request durations and two dependency durations per trace.
        return {
            f"dependency.{s.peer}" if s.peer else f"request.{s.service}": s.duration_ms
            for s in self.spans
            if s.duration_ms is not None
        }


def read_run(path: Path) -> list[Trace]:
    """Read a completed run. Only named, regular files under a local operator directory."""
    if path.is_symlink() or not path.is_dir():
        raise ValueError("Invalid evidence directory")
    groups: dict[UUID, list[Span]] = {}
    for name in ROUTES:
        with os.fdopen(
            os.open(path / f"{name}.jsonl", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
        ) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("Requires regular log files")
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES or (raw and not raw.endswith(b"\n")):
            raise ValueError("Oversized or unfinished evidence")
        for line in raw.splitlines():
            if len(line) > 4096:
                raise ValueError("Oversized event")
            span = Span.model_validate_json(line)
            if span.service != name:
                raise ValueError("Service mismatch")
            if span.operation in ("/health", "unmatched"):
                continue
            groups.setdefault(span.correlation_id, []).append(span)
            if len(groups) > 1000:
                raise ValueError("Too many correlations")
    return [Trace(spans=tuple(sorted(rows, key=lambda s: s.timestamp))) for rows in groups.values()]
