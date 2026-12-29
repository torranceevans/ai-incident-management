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

## Trace an OpenAI request without spending

Read the [live measurements](ai-evaluation.md) and the [provider tests](../tests/unit/test_openai_provider.py).
Follow `provider_mode` → `prepare` → `request_body` → `reserve` → `_call` →
`validate` and `validate_timing`. Find the exact fields that leave the host.
Identify where the secret enters the HTTP header and where usage is recorded
even if output validation fails. Compare the earliest complete paired run
with the final browser cases. Explain why correct IDs can coexist with wrong
timing and why a failed attempt must keep its spending reservation.

Independent exercise pending. Using mock transport only, supply a repeated
citation that conflicts with support. Predict the attempt count, local usage
and last stored report. Explain how to distinguish a rejected model answer
from a genuine authorization failure. Record demonstrated skills separately.

## Follow a Release 1 payment timeout

Use the [demo](demo.md) and follow one correlation ID from the HTTP result to
the stored report. Paths below refer to [the backend](../src/incident_intelligence/)
unless otherwise indicated. Work through one exercise at a time.

| Step | Trace the behavior | Independent exercise |
|---|---|---|
| S03 | In `demo.scenarios`, compare the caller response with the late payment span. Follow `telemetry.read_run` into `Trace.correlate` and `metrics`. | Explain why the five duration keys exclude UUIDs. Predict the outcome of a partial line. |
| S04 | Compare [the migration](../migrations/001_incidents.sql) with `incidents.transition`. Locate the lock, status update and history insert. | Demonstrate an invalid transition and verify that history stays intact. |
| S05 | Step through `detection.classify` and `ingest`. Identify the failure rule, unique correlation and partial index. | Predict incident counts for repeats at 59 seconds and one second later, then test the boundary. |
| S06 | Inspect the two messages and schema in `provider.local_model`. Compare a mocked 503 retry to a timeout in [provider tests](../tests/unit/test_provider.py). | Add a synthetic invalid answer and explain what the validator can prove. |
| S07 | Follow a paragraph through `knowledge.chunks`, `embed` and `retrieve`. Compare terms with the labeled queries. | Predict how a synonym changes the ranking. Measure Recall@2 separately from generation. |
| S08 | Compare the dictionaries built by `investigate.prepare` with retrieval enabled and disabled. | Trace a K reference to its stored paragraph. Demonstrate the behavior with an empty index. |
| S09 | Follow an E reference through `provider.validate` to a span. Compare handler time with the caller deadline. | Investigate a previously unseen trace and identify what would falsify the leading hypothesis. |
| S12 | Read [the paired evaluation](../tests/integration/test_evaluation.py) after making a prediction without labels. | Add a held-out synthetic case. Explain where keyword rank could give false confidence. |
| S14 | In [app.tsx](../console/src/app.tsx), trace `App`, `Workspace`, `Investigation` and `Refs` to a persisted report. | Reproduce the browser test's failed refresh and explain the recovery state. |
| S15 | Trace [verification](../scripts/verify.sh) from dependency locks to the process group and database shutdown. | Diagnose a disposable setup failure and show that unrelated workers were unaffected. |

For each exercise, record the predicted result, actual observation, explanation
and level of assistance in the mastery tracker. A completed walkthrough alone
does not establish independent competence.
