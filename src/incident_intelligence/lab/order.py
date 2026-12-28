"""Order orchestration with bounded synchronous-in-business-flow HTTP calls."""

import asyncio
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import ValidationError

from incident_intelligence.lab.contracts import (
    Contract,
    InventoryResponse,
    OrderRequest,
    OrderResponse,
    PaymentRequest,
    PaymentResponse,
)
from incident_intelligence.lab.evidence import CORRELATION_HEADER, emit, install_boundary

DEADLINE_SECONDS = 0.75
UNIT_PRICE_CENTS = 1500


async def call_dependency[T: Contract](
    client: httpx.AsyncClient,
    request: Request,
    peer: str,
    url: str,
    payload: Contract,
    model: type[T],
    deadline: float,
) -> T:
    start = perf_counter()
    fields = {
        "correlation_id": str(request.state.correlation_id),
        "request_id": str(request.state.request_id),
        "peer": peer,
    }
    emit("order", "dependency_started", **fields)
    status: int | None = None
    try:
        # HTTPX bounds network phases; asyncio.timeout also caps total call time.
        async with asyncio.timeout(deadline):
            response = await client.post(
                url,
                json=payload.model_dump(mode="json"),
                headers={CORRELATION_HEADER: fields["correlation_id"]},
            )
            status = response.status_code
            response.raise_for_status()
            result = model.model_validate_json(response.content)
    except (TimeoutError, httpx.TimeoutException):
        kind, code = "timeout", 504
    except httpx.HTTPStatusError:
        kind, code = "http_error", 502
    except httpx.RequestError:
        kind, code = "transport_error", 502
    except (ValidationError, ValueError):
        kind, code = "invalid_response", 502
    else:
        emit(
            "order",
            "dependency_completed",
            **fields,
            status_code=response.status_code,
            duration_ms=round((perf_counter() - start) * 1000, 2),
        )
        return result
    failure_fields: dict[str, str | int | float] = {
        **fields,
        "error_kind": kind,
        "duration_ms": round((perf_counter() - start) * 1000, 2),
    }
    if status is not None:
        failure_fields["downstream_status_code"] = status
    emit("order", "dependency_failed", **failure_fields)
    raise HTTPException(status_code=code, detail="Dependency request failed")


def local_base_url(value: str) -> str:
    """Only the local synthetic lab may receive outbound HTTP requests."""
    parsed = httpx.URL(value)
    if (
        parsed.scheme != "http"
        or parsed.host != "127.0.0.1"
        or parsed.port is None
        or not 1 <= parsed.port <= 65535
        or parsed.raw_path != b"/"
        or parsed.userinfo
        or parsed.fragment
    ):
        raise ValueError("Expected a loopback HTTP base URL with an explicit port")
    return str(parsed).rstrip("/")


def create_order_app(
    inventory_url: str | None = None,
    payment_url: str | None = None,
    deadline: float = DEADLINE_SECONDS,
) -> FastAPI:
    inventory = local_base_url(
        inventory_url or os.environ.get("LAB_INVENTORY_URL", "http://127.0.0.1:8002")
    )
    payment = local_base_url(
        payment_url or os.environ.get("LAB_PAYMENT_URL", "http://127.0.0.1:8003")
    )
    if not 0 < deadline <= 5:
        raise ValueError("Invalid downstream deadline")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with httpx.AsyncClient(
            timeout=deadline,
            follow_redirects=False,
            trust_env=False,
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        ) as client:
            app.state.client = client
            yield

    app = FastAPI(title="Synthetic Orders", lifespan=lifespan, redoc_url=None)
    install_boundary(app, "order")

    @app.post("/orders", response_model=OrderResponse, status_code=201)
    async def create_order(order: OrderRequest, request: Request) -> OrderResponse:
        client: httpx.AsyncClient = request.app.state.client
        available = await call_dependency(
            client,
            request,
            "inventory",
            inventory + "/availability",
            order,
            InventoryResponse,
            deadline,
        )
        if not available.available:
            raise HTTPException(status_code=409, detail="Item unavailable")
        authorization = await call_dependency(
            client,
            request,
            "payment",
            payment + "/authorize",
            PaymentRequest(amount_cents=order.quantity * UNIT_PRICE_CENTS),
            PaymentResponse,
            deadline,
        )
        if not authorization.approved:
            raise HTTPException(status_code=409, detail="Payment declined")
        return OrderResponse(order_id=str(uuid4()), authorization_id=authorization.authorization_id)

    return app
