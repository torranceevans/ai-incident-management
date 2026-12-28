from pathlib import Path
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from incident_intelligence.lab.contracts import OrderRequest, PaymentResponse
from incident_intelligence.lab.control import read_mode, reset, set_mode
from incident_intelligence.lab.evidence import correlation_id
from incident_intelligence.lab.order import local_base_url


def test_control_lifecycle(tmp_path: Path) -> None:
    assert read_mode(tmp_path, "inventory") == "healthy"
    set_mode(tmp_path, "inventory", "slow")
    set_mode(tmp_path, "payment", "timeout")
    assert read_mode(tmp_path, "inventory") == "slow"
    assert read_mode(tmp_path, "payment") == "timeout"
    reset(tmp_path)
    assert read_mode(tmp_path, "inventory") == "healthy"
    assert read_mode(tmp_path, "payment") == "healthy"


def test_invalid_controls(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        set_mode(tmp_path, "payment", "slow")
    with pytest.raises(ValueError):
        set_mode(tmp_path, "../other", "healthy")
    (tmp_path / "inventory.mode").write_text("unrecognized", encoding="utf-8")
    with pytest.raises(ValueError):
        read_mode(tmp_path, "inventory")


@pytest.mark.parametrize("incoming", [None, "unsafe\nvalue", "x" * 100, str(UUID(int=0))])
def test_invalid_correlation_replaced(incoming: str | None) -> None:
    value = correlation_id(incoming)
    assert UUID(value).version == 4
    assert value != incoming


def test_valid_correlation_preserved() -> None:
    value = str(uuid4())
    assert correlation_id(value) == value


@pytest.mark.parametrize("quantity", [0, 11, "2", True])
def test_strict_order_contract(quantity: object) -> None:
    with pytest.raises(ValidationError):
        OrderRequest.model_validate({"sku": "LAB-WIDGET", "quantity": quantity})


def test_strict_payment_contract() -> None:
    with pytest.raises(ValidationError):
        PaymentResponse.model_validate_json('{"approved":"yes","authorization_id":123}')
    with pytest.raises(ValidationError):
        PaymentResponse.model_validate_json(
            '{"approved":true,"authorization_id":"abc","extra":true}'
        )


def test_local_dependency_url() -> None:
    assert local_base_url("http://127.0.0.1:8002/") == "http://127.0.0.1:8002"


@pytest.mark.parametrize(
    "value",
    [
        "https://127.0.0.1:8002",
        "http://example.invalid:8002",
        "http://127.0.0.1:8002/path",
        "http://127.0.0.1:8002?query=secret",
        "http://user@127.0.0.1:8002",
        "http://127.0.0.1:8002/#fragment",
        "http://127.0.0.1",
    ],
)
def test_nonlocal_or_invalid_dependency_url(value: str) -> None:
    with pytest.raises(ValueError):
        local_base_url(value)
