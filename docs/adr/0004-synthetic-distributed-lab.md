# ADR 0004 — Independently running synthetic incident lab

Implemented and verified locally for S02 on 2026-12-28.

The incident-intelligence API remains a modular monolith (ADR 0001). The lab is a
separate subpackage and three independent Uvicorn processes: order orchestration,
inventory availability, and synthetic payment authorization. The order service uses
HTTPX over loopback, sequentially checks inventory and authorizes payment, and returns
201 only after both contracts pass. No database, gateway, broker, or notification
service is required to exercise partial failure. The existing HTTPX locked package is
promoted from development to runtime; no new package versions are introduced.

A shared HTTP client is scoped to the order service lifespan, with connection limits,
no redirects/proxy inheritance, a 750 ms total deadline per call, and zero retries.
Non-2xx upstream and transport failures map to 502; deadline failures to 504; strict
response validation failures to 502. No retry is safe to assume for an unknown payment
outcome; there is no idempotency/persistence in this lab. Sequential per-call budgets
are not a global end-to-end deadline. Python async I/O does not turn the business
workflow into asynchronous messaging.

The standard-library JSON evidence emitter is intentionally small and isolated from
S01's structlog configuration. Each process has a stable service identity, a generated
request UUID, UTC timestamps, and request/dependency durations. Order always creates a
new correlation UUID; local downstreams accept only canonical UUID4 headers. These
identifiers are not authentication. Bind the launcher to 127.0.0.1 only. Restrict
outbound base URLs to HTTP loopback with explicit ports. This is a local synthetic
simulation, not an authorized production payment or deployment platform.

Alternatives: in-process mocks (insufficient for network failure evidence); Docker
Compose (useful for container networking, but Docker unavailable in current workspace;
deferred rather than claim unverified container execution); adding a broker/database
(now unnecessary). A repeatable subprocess launcher provides real independent HTTP
processes and controlled startup/cleanup today. S03 owns evidence ingestion and deeper
telemetry; later releases may add container deployment and async messaging if justified.
