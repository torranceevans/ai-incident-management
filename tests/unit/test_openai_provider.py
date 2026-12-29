import asyncio
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import httpx
import pytest
from pydantic import SecretStr

from incident_intelligence import openai_provider as api
from incident_intelligence.core import openai_key
from incident_intelligence.core.config import Settings
from incident_intelligence.investigate import provider_mode
from incident_intelligence.provider import Context, offline

CTX = Context(observations={"E1": "payment timeout"}, knowledge={"K1": "Payment runbook"})


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(api, "LEDGER", tmp_path / "private" / "test.db")
    monkeypatch.setattr(openai_key, "resolve", lambda _: SecretStr("synthetic"))


def reply(bad: bool = False) -> dict[str, object]:
    answer, _ = offline(CTX, "timeout", "payment", "E1", None, False)
    if bad:
        answer.hypotheses[0].support = ["E99"]
    return {
        "status": "completed",
        "model": api.MODEL,
        "usage": {
            "input_tokens": 1000,
            "output_tokens": 400,
            "input_tokens_details": {"cached_tokens": 100},
        },
        "output": [
            {"type": "reasoning"},
            {
                "role": "assistant",
                "type": "message",
                "content": [{"type": "output_text", "text": answer.model_dump_json()}],
            },
        ],
    }


def test_openai_retry_usage_and_projection() -> None:
    calls = []

    def respond(req: httpx.Request) -> httpx.Response:
        assert req.method == "POST" and str(req.url) == api.ENDPOINT
        assert "authorization" in req.headers
        data = json.loads(req.content)
        calls.append(data)
        assert data["store"] is False and "tools" not in data
        assert data["max_output_tokens"] == api.MAX_OUTPUT and data["model"] == api.MODEL
        assert data["text"]["format"]["strict"] is True
        fields = data["text"]["format"]["schema"]["properties"]
        assert fields["facts"]["items"]["enum"] == ["E1"]
        assert fields["sources"]["items"]["enum"] == ["K1"]
        assert json.loads(data["input"]) == CTX.model_dump()
        assert b"E99" not in req.content
        return httpx.Response(200, json=reply(bad=len(calls) == 1))

    result, audit = asyncio.run(api.responses(CTX, Settings(), httpx.MockTransport(respond)))
    assert result.facts == ["E1"] and audit.provider == "openai" and audit.attempts == 2
    assert audit.input_tokens == 2000 and audit.cached_tokens == 200 and audit.output_tokens == 800
    assert audit.cost_nusd == 2 * (900 * 750 + 100 * 75 + 400 * 4500)
    with closing(sqlite3.connect(api.LEDGER)) as db:
        assert db.execute("select sum(cost_nusd) from call").fetchone()[0] == audit.cost_nusd


@pytest.mark.parametrize(
    "problem", ["invalid", "refusal", "incomplete", "large", "redirect", "denied", "timeout"]
)
def test_fail_closed(problem: str) -> None:
    calls = 0

    def respond(req: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if problem == "timeout":
            raise httpx.ReadTimeout("test")
        if problem == "large":
            return httpx.Response(200, content=b" " * 65537)
        if problem == "redirect":
            return httpx.Response(307, headers={"location": "https://example.invalid/"})
        if problem == "denied":
            return httpx.Response(403)
        data = reply(bad=True)
        if problem == "refusal":
            data["output"] = [
                {"role": "assistant", "type": "message", "content": [{"type": "refusal"}]}
            ]
        if problem == "incomplete":
            data["status"] = "incomplete"
        return httpx.Response(200, json=data)

    with pytest.raises((api.ProviderError, httpx.ReadTimeout)):
        asyncio.run(api.responses(CTX, Settings(), httpx.MockTransport(respond)))
    assert calls == (2 if problem == "invalid" else 1)
    with closing(sqlite3.connect(api.LEDGER)) as db:
        assert db.execute("select count(*) from call").fetchone()[0] == calls


def test_concurrent_limit_survives_reopen(monkeypatch: pytest.MonkeyPatch) -> None:
    assert api.MAX_INPUT * 750 + api.MAX_OUTPUT * 4500 <= api.RESERVATION_NUSD
    assert api.REQUEST_LIMIT * api.RESERVATION_NUSD <= api.BUDGET_NUSD
    monkeypatch.setattr(api, "BUDGET_NUSD", 2 * api.RESERVATION_NUSD)

    def claim(_: int) -> bool:
        try:
            api.reserve()
            return True
        except api.BudgetExceeded:
            return False

    with ThreadPoolExecutor(4) as pool:
        assert sum(pool.map(claim, range(5))) == 2
    with pytest.raises(api.BudgetExceeded):
        api.reserve()
    monkeypatch.setattr(api, "BUDGET_NUSD", 1_000_000_000)
    monkeypatch.setattr(api, "REQUEST_LIMIT", 2)
    with pytest.raises(api.BudgetExceeded):
        api.reserve()


def test_live_mode_and_input_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    assert provider_mode() == "offline"
    monkeypatch.setenv("INCIDENT_LOCAL_MODEL", "test")
    assert provider_mode() == "ollama"
    monkeypatch.setenv("INCIDENT_PROVIDER", "live")
    assert provider_mode() == "openai"
    monkeypatch.setenv("INCIDENT_PROVIDER", "other")
    assert provider_mode() == "unavailable"
    with pytest.raises(ValueError):
        api.request_body(Context(observations={"E1": "x" * 3501}, knowledge={}))
    body = api.request_body(Context(observations={"E1": "token=synthetic-only"}, knowledge={}))
    assert b"synthetic-only" not in body
    assert json.loads(body)["text"]["format"]["schema"]["properties"]["sources"]["maxItems"] == 0


def test_timing_claims() -> None:
    context = Context(
        observations={"E1": "handler completed before order completion"}, knowledge={}
    )
    report, _ = offline(context, "invalid_response", "payment", "E1", None, False)
    api.validate_timing(report, context)
    report.summary = "There was a late successful handler."
    with pytest.raises(ValueError):
        api.validate_timing(report, context)
    report.summary = "The handler exceeded its own deadline."
    with pytest.raises(ValueError):
        api.validate_timing(report, context)
