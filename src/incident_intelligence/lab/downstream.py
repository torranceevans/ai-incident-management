"""Two independently hosted synthetic downstream service factories."""

import asyncio
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from incident_intelligence.lab.contracts import (
    InventoryResponse,
    OrderRequest,
    PaymentRequest,
    PaymentResponse,
)
from incident_intelligence.lab.control import control_dir, read_mode
from incident_intelligence.lab.evidence import install_boundary

SLOW_SECONDS = 0.25
TIMEOUT_SECONDS = 1.5


def create_inventory_app(directory: Path | None = None) -> FastAPI:
    controls = directory if directory is not None else control_dir()
    app = FastAPI(title="Synthetic Inventory", redoc_url=None)
    install_boundary(app, "inventory")

    @app.post("/availability", response_model=InventoryResponse)
    async def availability(order: OrderRequest) -> InventoryResponse | JSONResponse:
        mode = read_mode(controls, "inventory")
        if mode == "unavailable":
            return JSONResponse(status_code=503, content={"detail": "Service unavailable"})
        if mode == "slow":
            await asyncio.sleep(SLOW_SECONDS)
        return InventoryResponse(available=order.sku == "LAB-WIDGET" and order.quantity <= 5)

    return app


def create_payment_app(directory: Path | None = None) -> FastAPI:
    controls = directory if directory is not None else control_dir()
    app = FastAPI(title="Synthetic Payment", redoc_url=None)
    install_boundary(app, "payment")

    @app.post("/authorize", response_model=PaymentResponse)
    async def authorize(payment: PaymentRequest) -> PaymentResponse | JSONResponse:
        mode = read_mode(controls, "payment")
        if mode == "timeout":
            await asyncio.sleep(TIMEOUT_SECONDS)
        if mode == "malformed":
            # Bypass response validation to simulate a real upstream contract break.
            return JSONResponse(content={"approved": "yes", "authorization_id": 123})
        return PaymentResponse(approved=True, authorization_id=str(uuid4()))

    return app
