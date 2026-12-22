# ADR 0003 — Conservative local API boundary
Status: Implemented routine S01 decision.

Use a typed /health liveness endpoint, generated UUID per request, structured JSON events, and generic 500 responses. No payloads or exception messages in request logs. A dependency readiness probe would be misleading before external dependencies exist; defer until S04. Incoming IDs are not accepted until the S03 trust and propagation model is designed. Process-global structlog configuration is set in lifespan; separate app instances with different settings should not share a process concurrently. No remote deployment until access controls are designed.
