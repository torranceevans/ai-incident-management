"""Strict synthetic HTTP contracts; no real inventory or payment data."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Sku = Annotated[str, Field(min_length=1, max_length=32, pattern=r"^[A-Z0-9-]+$")]
Quantity = Annotated[int, Field(ge=1, le=10)]
Amount = Annotated[int, Field(ge=1, le=100_000)]


class Contract(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class OrderRequest(Contract):
    sku: Sku
    quantity: Quantity


class InventoryResponse(Contract):
    available: bool


class PaymentRequest(Contract):
    amount_cents: Amount


class PaymentResponse(Contract):
    approved: bool
    authorization_id: Annotated[str, Field(min_length=1, max_length=64)]


class OrderResponse(Contract):
    order_id: str
    status: Literal["accepted"] = "accepted"
    authorization_id: str
