# Architecture

Release 1 uses a modular Python backend and a separate synthetic service lab.
[Architecture decisions](adr/) explain the boundaries. See the [roadmap](roadmap.md)
and [technical debt](technical-debt.md) for reserved work and current limits.

## From an order to a report

```mermaid
flowchart LR
  A[Three HTTP services] --> B[Completed JSONL run]
  B --> C[Validate spans and correlate]
  C --> D[Classify and deduplicate]
  D --> P[(PostgreSQL)]
  K[Original runbooks] --> V[(pgvector)]
  V --> I[Build bounded context]
  P --> I
  I --> M[OpenAI Responses, offline templates or local Ollama]
  M --> G[Validate schema and citations]
  G --> P
  P <--> F[FastAPI]
  F <--> R[React console]
  E[Evaluator labels] --> T[Separate evaluation harness]
  G --> T
```

The CLI imports a completed run. It accepts three named regular files, groups
validated observations by correlation UUID, normalizes times to UTC and derives
up to five duration metrics per trace. A failed dependency takes precedence
over a successful dependency taking at least 200 ms. The latter can raise a
medium incident even if the order succeeded.

[ADR 0006](adr/0006-local-evidence.md) describes the storage contract.
A correlation lock serializes replay. One transaction inserts the observation,
upserts an active incident when needed and records its initial state. A partial
unique index groups active incidents by dependency, symptom and UTC minute.
Healthy traces have no incident. Triggers reject updates and deletes on
observations and transition history. This is local application integrity.
A database administrator remains trusted.

## Investigation and lifecycle

```mermaid
sequenceDiagram
  participant UI as Console
  participant API as FastAPI
  participant DB as PostgreSQL
  participant A as Investigator
  UI->>API: Select incident
  API->>DB: Read detail and history in one snapshot
  DB-->>API: Timeline and observed traces
  API-->>UI: Incident detail
  UI->>API: POST investigation
  API->>DB: Load evidence and up to two runbook chunks
  API->>A: Project first trace and curated excerpts
  A-->>API: Structured analysis and usage metadata
  alt Schema and citations valid
    API->>DB: Insert report with source snapshot
    API-->>UI: 201 report
  else Invalid output or provider failure
    API-->>UI: 502 and retain last success
  end
  UI->>API: Acknowledge or resolve
  API->>DB: Lock row and append valid transition
  API-->>UI: Updated detail or 409
```

Under `/api/incidents`, GET lists the latest 100 incidents. GET on an ID
returns its timeline and earliest 20 traces. POST to its `transition` endpoint
allows open → investigating → resolved. A status change has no effect on the lab.
POST to `investigations` creates a report. GET on `investigations/latest`
returns the newest saved report or null. Only the server selects provider mode.

Facts point to original observations. Hypotheses carry support, possible
counterevidence, gaps and diagnostics. Runbook references provide context.
Neither citation membership nor a model score proves a cause.
[ADR 0007](adr/0007-investigation.md) records the input and execution limits.
[ADR 0008](adr/0008-openai-responses.md) extends the provider boundary.
Both live OpenAI and deterministic paths were exercised. Ollama uses a mock
transport in the regression suite. GET `/api/investigation-mode` lets the
console warn about live charges. The server resolves provider settings and
the credential. A private SQLite ledger reserves each attempt independently
of the disposable PostgreSQL database. OpenAI receives only selected completed
events and at most one runbook excerpt. The API retains the full local trace.
Validated reports include the model, usage, retries and cost estimate.
Local budget exhaustion returns 429 and provider failures return 502.

## Repository map

| Path | Responsibility |
|---|---|
| [Backend](../src/incident_intelligence/) | App factory, typed API, lab, telemetry, detection, storage and investigation |
| [SQL](../migrations/) | Incident history, runbook vectors and investigation reports |
| [Runbooks](../knowledge/) | Allowlisted investigation sources |
| [Evaluator](../evaluation/s02/) | Synthetic answer key outside investigation inputs |
| [Console](../console/src/) | React workspace, HTTP client and visual presentation |
| [Tests](../tests/) and [browser checks](../console/browser.mjs) | Unit, API, database, HTTP, retrieval, evaluation and browser assertions |
| [Scripts](../scripts/) | Local verification and project database lifecycle |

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

The app factory now registers incident and investigation routers alongside health. It serves the built console when present. The original health contract remains independent of PostgreSQL and model availability.

The original S01 health path has no external integrations. The opt-in live investigation path uses OpenAI with synthetic data. Generated IDs are not auth tokens; hiding docs is not an access control. Review before adding endpoint inputs, externally accessible interfaces or real secrets.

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
  L -.-> N[S03 telemetry ingestion]
  K[Evaluator-only ground truth] -.-> E[Isolated evaluation harness]
  B[Existing incident intelligence API :8000]
  N -.-> B
```

Solid lines show HTTP requests and responses. Dotted lines show local controls,
evidence and ingestion. All three lab services run as independent
Uvicorn processes. The order
service performs sequential HTTP calls with a per-call 750 ms deadline, strict response
validation, and no automatic retries. Inventory checks availability only; payment
creates a synthetic UUID only. The lab has no database or distributed transaction. The investigation backend stores evidence separately.

Each request has a local request UUID; the order service creates the correlation UUID
and propagates it to downstream HTTP requests. Each service emits JSON evidence with
stable service identity and UTC timestamps. Runtime evidence does not include injected
mode labels. The evaluator-only fixture is not an input to the investigation
pipeline. See ADRs 0004–0005 and the operator guide for trust and fault boundaries.
