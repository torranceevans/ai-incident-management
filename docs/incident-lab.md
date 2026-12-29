# S02 — Operator guide and incident scenario catalog

This is an original synthetic order-processing lab. No inventory stock, card details,
customer information, funds movement, or durable order state exists. The healthy request
checks synthetic SKU LAB-WIDGET, quantity 1–5, and simulates payment authorization at
1500 cents per unit. Quantity 6–10 or an unknown SKU is a normal business rejection
(409), not an incident. Invalid request contracts return 422 without forwarding.

## Launch (local Linux, from repository root)

```bash
uv sync --locked
uv run --locked python -m incident_intelligence.lab.run
```

The launcher starts inventory on port 8002, payment on 8003 and order on 8001,
all bound to 127.0.0.1, with distinct processes. It checks each liveness endpoint,
resets controls at startup, and records JSONL and stderr per process in a new
`.lab-evidence/<UTC-run-id>/` directory. `Ctrl+C` stops the lab processes only.
The existing incident-intelligence API on port 8000 can run separately.

In a second VS Code terminal, from the same repository root:

```bash
curl -sS -i -X POST http://127.0.0.1:8001/orders \
  -H 'Content-Type: application/json' \
  -d '{"sku":"LAB-WIDGET","quantity":2}'
```

Healthy response: HTTP 201, `status: accepted`, synthetic order and authorization
UUIDs, X-Correlation-ID and X-Request-ID response headers. Swagger UI:
http://127.0.0.1:8001/docs. Direct inventory/payment health is liveness only.

## Scenario catalog (operator and evaluator only)

Run one fault at a time; after setting a mode, repeat the order curl above. The
underlying cause and full expected evidence are in `evaluation/s02/ground_truth.json`.
The test suite verifies all rows and successful reset without restarting services.

| ID | Mode | Trigger suffix | Expected symptoms / affected services |
|---|---|---|---|
| S00 | Healthy | `reset` | Order 201; inventory/payment 200; all share correlation ID |
| S01 | Downstream failure | `set inventory unavailable` | Inventory 503; order 502; payment not called |
| S02 | Timeout | `set payment timeout` | Inventory 200; order 504 at ~750 ms; payment eventually completes its handler |
| S03 | Malformed response | `set payment malformed` | Payment 200 but invalid types; order 502; inventory healthy |
| S04 | Latency | `set inventory slow` | Inventory delayed 250 ms; order still 201; payment healthy |

Example fault and recovery:

```bash
uv run --locked python -m incident_intelligence.lab.control set payment timeout
# repeat the curl; expect 504
uv run --locked python -m incident_intelligence.lab.control reset
# repeat the curl; expect 201
```

Reset applies to new requests. In-flight delayed requests may finish after reset;
this is intentional and useful for investigating a timeout versus downstream outcome.
The launcher starts healthy every time. The control CLI can be used even if the lab
is stopped, but the next launcher startup resets it. If LAB_CONTROL_DIR is customized,
use the same environment in both terminals. Never expose lab services beyond loopback.

## Evidence inspection

```bash
ls -lt .lab-evidence
# replace RUN with the directory name printed by the launcher
cat .lab-evidence/RUN/order.jsonl
cat .lab-evidence/RUN/inventory.jsonl
cat .lab-evidence/RUN/payment.jsonl
# substitute the X-Correlation-ID from the order response
grep 'CORRELATION_ID' .lab-evidence/RUN/*.jsonl
```

Each line is one JSON event with UTC timestamp, service, event, level, correlation_id,
request_id, and relevant bounded fields (operation, status_code, duration_ms, peer,
error_kind or downstream_status_code). `request_completed` describes handler/response
creation, not guaranteed client delivery. An order can time out even if the downstream
handler later creates a 200. The timeout test asserts that distinction. Health probes
also produce evidence; exclude them from order workload analysis by operation.

The correlation ID groups a logical order across services; each service has a distinct
request ID. Order creates a new correlation ID even if the client supplied one; the two
local downstreams preserve a valid UUID4 propagated by order. The logs do not record
mode labels or raw payloads. S03 ingestion reads only the selected service
JSONL files; do not ingest the evaluator answer key, control files, operator guide,
source code, stderr, test output or arbitrary repository files into AI context.

## Automated verification

```bash
uv run --locked pytest tests/lab -q -s
./scripts/verify.sh
```

The verifier provisions PostgreSQL and the browser workflow for the full suite.
See the [runbook](demo.md) for importing a completed run.
The HTTP scenario tests create three separate subprocesses on temporary loopback ports and
isolated temporary control/evidence directories. They do not use an HTTP mock. Test
processes are stopped on exit. A separate POSIX test verifies that a live listener
blocks startup and that a closed connection in TIME_WAIT allows immediate restart.
See [local results and limitations](s02-verification.md). Docker, a database, retries, event broker and actual payment
side effects are not part of this segment.
