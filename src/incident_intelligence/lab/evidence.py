"""Operational evidence only; no payloads, injected mode labels or raw errors."""

import json
from datetime import UTC, datetime
from time import perf_counter
from typing import Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint

Service = Literal["order", "inventory", "payment"]
CORRELATION_HEADER = "X-Correlation-ID"
REQUEST_HEADER = "X-Request-ID"


def correlation_id(incoming: str | None) -> str:
    """Accept only canonical UUID4 values on internal service boundaries."""
    if incoming is not None and len(incoming) == 36:
        try:
            value = UUID(incoming)
            if value.version == 4 and str(value) == incoming:
                return incoming
        except ValueError:
            pass
    return str(uuid4())


def emit(service: Service, event: str, **fields: str | int | float) -> None:
    # Single JSON line, stdout, UTC, compatible field names with S01.
    print(
        json.dumps(
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "service": service,
                "event": event,
                "level": "error" if event in {"request_failed", "dependency_failed"} else "info",
                **fields,
            },
            separators=(",", ":"),
        ),
        flush=True,
    )


def install_boundary(app: FastAPI, service: Service) -> None:
    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": "Invalid request"})

    @app.middleware("http")
    async def request_context(request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = str(uuid4())
        # The public-facing order boundary always starts a fresh correlation chain.
        incoming = None if service == "order" else request.headers.get(CORRELATION_HEADER)
        cid = correlation_id(incoming)
        request.state.correlation_id = cid
        request.state.request_id = request_id
        start = perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            emit(
                service,
                "request_failed",
                correlation_id=cid,
                request_id=request_id,
                error_type=type(exc).__name__,
            )
            response = JSONResponse(status_code=500, content={"detail": "Internal server error"})
        response.headers[CORRELATION_HEADER] = cid
        response.headers[REQUEST_HEADER] = request_id
        route = request.scope.get("route")
        operation = getattr(route, "path", "unmatched")
        emit(
            service,
            "request_completed",
            correlation_id=cid,
            request_id=request_id,
            operation=operation,
            method=request.method,
            status_code=response.status_code,
            duration_ms=round((perf_counter() - start) * 1000, 2),
        )
        return response

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": service}
