# S01 architecture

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

The backend is a modular monolith. Keep routing/serialization separate from future incident domain and persistence modules. S02's synthetic distributed lab is a separate group of services, not a reason to split the incident backend itself. S03 will add cross-service telemetry and correlation. S04 introduces persisted incident models, PostgreSQL and lifecycle rules. LLMs, retrieval, external services, database readiness, auth and remediation are deliberately not implemented here.

Security: no personal/production data, paid AI calls, external services, public deployment or arbitrary execution. Generated IDs are not auth tokens; hiding docs is not an access control. Review before adding endpoint inputs, externally accessible interfaces or real secrets.
