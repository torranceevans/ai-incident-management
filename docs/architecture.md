# Architecture

The implemented system consists of the S01 backend and the separate S02 lab.
[Architecture decisions](adr/) document the constraints. Forward references and
future integrations provide context pending the [master roadmap](roadmap.md).
See [technical debt](technical-debt.md) for open operating limits.

## S01 architecture

```mermaid
flowchart TD
  A[Local ASGI server: Uvicorn] --> B[FastAPI app factory]
  C[Environment or .env] --> D[Validated Settings]
  D --> B
  B --> E[Request context middleware]
  E --> F[Health router]
  F --> G[Typed Pydantic health response]
  G --> E
  E --> H[JSON request events]
  E --> I[HTTP response + generated request ID]
  E --> J[Safe generic 500 on unhandled downstream error]
  J --> I
```

Configuration is loaded once per app creation; the lifespan configures logging and emits lifecycle events. A request-scoped internally generated UUID is attached to the response and log events. Logging excludes bodies, raw paths, query values, raw incoming headers and exception messages. Uvicorn access logging is disabled by the documented launch command to avoid duplicating potentially sensitive request URLs. Logs are local stdout, not a durable audit trail. Streaming errors after response start are outside this middleware's catch boundary; no streaming routes exist.

The backend is a modular monolith. Keep routing/serialization separate from future incident domain and persistence modules. S02's synthetic distributed lab is a separate group of services, not a reason to split the incident backend itself. Earlier plans refer to S03 telemetry and correlation, then S04 persisted incident models, PostgreSQL and lifecycle rules. Confirm sequencing during roadmap import. LLMs, retrieval, external services, database readiness, auth and remediation are deliberately not implemented here.

Security: no personal/production data, paid AI calls, external services, public deployment or arbitrary execution. Generated IDs are not auth tokens; hiding docs is not an access control. Review before adding endpoint inputs, externally accessible interfaces or real secrets.

## S02 architecture — independently running synthetic services

```mermaid
flowchart TD
  C[Local synthetic client] -->|POST /orders| O[Order service :8001]
  O -->|1. POST /availability| I[Inventory service :8002]
  O -->|2. POST /authorize if available| P[Payment simulator :8003]
  I -->|HTTP result| O
  P -->|HTTP result| O
  O -->|HTTP response + correlation ID| C
  X[Local operator CLI] -.-> F[Local fault control files]
  F -.-> I
  F -.-> P
  O -.-> L[Run-specific service JSONL evidence]
  I -.-> L
  P -.-> L
  L -.-> N[Future S03 telemetry ingestion]
  K[Evaluator-only ground truth] -.-> E[Future isolated evaluation harness]
  B[Existing incident intelligence API :8000]
  N -.-> B
```

Solid lines show HTTP requests and responses. Dotted lines show local controls,
evidence and planned integrations. All three lab services run as independent
Uvicorn processes. The existing backend is unchanged. The order
service performs sequential HTTP calls with a per-call 750 ms deadline, strict response
validation, and no automatic retries. Inventory checks availability only; payment
creates a synthetic UUID only. No data store or distributed transaction is implemented.

Each request has a local request UUID; the order service creates the correlation UUID
and propagates it to downstream HTTP requests. Each service emits JSON evidence with
stable service identity and UTC timestamps. Runtime evidence does not include injected
mode labels. The evaluator-only fixture is not an input to the future investigation
pipeline. See ADRs 0004–0005 and the operator guide for trust and fault boundaries.
