# Technical debt and operating limits

All entries below remain **open** as of 2026-12-28. They describe the verified
S01/S02 baseline. They do not assign features to a release. Close an entry only
with a linked decision or change and supporting verification. See the
[S01 record](verification.md) and [S02 evidence](s02-verification.md).

| Area | Current limit or risk | Evidence needed to reassess |
|---|---|---|
| Dependencies | Starlette 1.11.2 warns about HTTPX 0.29.0 in TestClient. The suite still passes. | A compatible locked client upgrade with API regression results and no suppressed warning. |
| Coverage | 327 of 371 statements covered. The 44 misses include CLI entry points, startup and forced cleanup, transport failures and error handlers. Branch coverage is unknown. | Targeted failure tests and updated coverage with subprocesses included. |
| Runtime | Three synthetic Uvicorn services use localhost. The OS user and controls are trusted. Port preflight cannot reserve a port until startup. Docker Compose remains deferred. | Repeatable isolation, start, stop and recovery checks in any approved additional runtime. |
| Evidence | JSONL and stdout have no durability, retention or rotation guarantees. The lab and backend use separate emitters. | Approved retention, failure and recovery behavior tested against loss, duplication and rotation. |
| Reliability | Sequential calls have 750 ms per dependency and no overall deadline. A late payment result is possible after timeout. There is no retry, idempotency, reconciliation or durable transaction. | An approved failure policy and tests for uncertain outcomes before any real effects or retries. |
| Fault controls | File reads are synchronous. Reset is atomic per file only. In-flight requests can finish with the old mode. | Concurrent reset and in-flight behavior measured against an explicit contract. |
| AI isolation | The answer key is public. Operational fields exclude labels, but no investigation pipeline has demonstrated end-to-end separation. | Positive and negative context and retrieval tests against the exclusions in [ADR 0005](adr/0005-fault-controls-and-evaluation-boundary.md). |
| Production security | No application authentication, access controls, TLS, global size limits or rate limiting. Health is liveness only. The project has no production readiness or dependency vulnerability assessment. | Security review and verified controls before any approved external exposure. Keep the current lab local. |
| Capacity | Single-run durations provide no load, concurrency or scalability guarantees. | A defined workload, repeatable measurements and approved performance criteria. |
