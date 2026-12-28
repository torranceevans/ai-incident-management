# Reverse-engineering walkthrough

## Recording independent learning

For each delivered milestone, trace a real input through the relevant boundaries,
predict one failure and compare the prediction with observed evidence. Explain the
trade-offs using the [decisions](adr/). Keep guided walkthroughs distinct from
independent exercises. Record the date, task, level of assistance, evidence and
remaining gaps in the mastery section of [progress](progress.md). Automated
verification alone leaves mastery unchanged.

## S01 walkthrough

Start in pyproject.toml: distinguish project metadata, dependency groups, the generated lock, and the package install. Compare Maven POM, test scope and classpath with uv, .venv and Python imports. Then trace the startup command: uv selects Python and installed dependencies, Uvicorn calls create_app, Settings validates environment values, FastAPI runs lifespan. A GET /health executes request_context, the router, a typed Pydantic response and serialization; middleware attaches X-Request-ID and writes the JSON event. Review core/errors.py and the forced-failure test to see why raw exceptions do not reach clients. Logs are operational evidence, not yet persisted audit records.

Alternative choices and tradeoffs are in the ADRs. Examine tests/integration/test_api.py alongside the routes, and tests/unit/test_config.py alongside config. Unit tests isolate setting validation; TestClient integrates routing, middleware, serialization and lifespan without a real socket.

## Independent exercise (not started)

Add GET /version with a typed response containing only the installed version, then add a contract test. Explain where the route and schema belong and how the app factory registers the router. Run the tests and defend why this endpoint is not a readiness check. Work one action at a time with mentor hints; do not mark demonstrated until the owner independently completes and explains it. No learning exercise blocks delivery.

## S02 walkthrough (owner exercises pending)

Start in lab/run.py: the launcher creates three subprocesses and checks liveness. Trace
POST /orders in lab/order.py through lab/contracts.py, then call_dependency, HTTPX, the
inventory factory in lab/downstream.py, the payment factory and final response. Notice
that each await allows the event loop to serve other work, but the order workflow still
waits synchronously for dependent HTTP results. Compare with a Kafka workflow where a
producer can return before a consumer processes its event.

Next trace the timeout: the 750 ms asyncio deadline in order.py cancels the local wait;
the payment handler's 1500 ms sleep can still finish. Cancellation of a caller's wait
is not a rollback of another process. Retrying a payment with an unknown outcome is
unsafe without idempotency and reconciliation. Read the strict response models and the
malformed-response branch: HTTP 200 alone is not evidence of a valid contract.

In lab/evidence.py, inspect how the order boundary generates a correlation UUID,
downstream accepts valid internal UUID4, and each service generates its own request ID.
Compare the three JSONL files using one correlation ID. Then inspect lab/control.py and
tests/lab/test_lab_network.py to see trigger/reset and assertions. Separate observations
from the known evaluator cause in evaluation/s02/ground_truth.json.

Independent exercise (not started): add a new inventory fault returning a valid HTTP
response with an unexpected schema. Write a unit/real-network test for the expected
order result, verify a reset, and explain why this fault is a contract error rather than
a service outage. Work one action at a time, hints before solutions. No mastery status
changes until independently demonstrated.
