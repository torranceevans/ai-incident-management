import asyncio

import httpx
import pytest

from incident_intelligence.provider import Analysis, Context, Hypothesis, local_model, validate


def example() -> Analysis:
    a = Hypothesis(
        explanation="Slow service",
        support=["E1"],
        contradictions=[],
        missing="Queue depth",
        confidence="low",
        diagnostic="Check timing",
    )
    return Analysis(
        summary="Delay possible",
        facts=["E1"],
        hypotheses=[a, a.model_copy(update={"explanation": "Transit time"})],
        unknowns=["Capacity"],
        recommendations=["Inspect spans"],
        sources=[],
    )


def test_provider_transport() -> None:
    context = Context(observations={"E1": "token=synthetic-only"}, knowledge={})
    calls = []

    def respond(req: httpx.Request) -> httpx.Response:
        assert b"synthetic-only" not in req.content and req.url.host == "127.0.0.1"
        calls.append(req)
        if len(calls) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "message": {"content": example().model_dump_json()},
                "done": True,
                "prompt_eval_count": 100,
                "eval_count": 10,
            },
        )

    value, audit = asyncio.run(local_model(context, "mock", httpx.MockTransport(respond)))
    assert value == example() and audit.attempts == 2 and audit.output_tokens == 10

    def fail(req: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("synthetic")

    with pytest.raises(httpx.ReadTimeout):
        asyncio.run(local_model(context, "mock", httpx.MockTransport(fail)))
    with pytest.raises(ValueError):
        asyncio.run(
            local_model(
                context, "mock", httpx.MockTransport(lambda _: httpx.Response(200, json={}))
            )
        )
    with pytest.raises(ValueError):
        asyncio.run(local_model(context, "cloud"))


def test_invalid_references() -> None:
    context = Context(observations={"E1": "test"}, knowledge={})
    for target in ["facts", "support", "contradictions", "sources"]:
        answer = example()
        getattr(answer if target in ("facts", "sources") else answer.hypotheses[0], target).append(
            "K1" if target == "sources" else "E2"
        )
        with pytest.raises(ValueError):
            validate(answer, context)
    with pytest.raises(ValueError):
        Analysis.model_validate_json(example().model_dump_json().replace("Slow service", "See E99"))


def test_offline_is_labeled() -> None:
    from incident_intelligence.provider import offline

    ctx = Context(observations={"E1": "timeout"}, knowledge={})
    answer, audit = offline(ctx, "timeout", "payment", "E1", None, False)
    assert audit.provider == "offline" and not answer.sources
    assert answer.hypotheses[0].confidence == "low"
