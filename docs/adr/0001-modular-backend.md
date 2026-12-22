# ADR 0001 — Modular Python backend
Status: Accepted in approved roadmap; implementation detail documented in S01.

Use a src-layout installable Python package with FastAPI and an application factory. Separate API, data contracts and cross-cutting configuration/logging boundaries. Future domain and storage modules will be added when needed. Alternatives: flat single-file prototype (lower initial friction, harder to extend); independent incident microservices (premature deployment and integration cost). The modular monolith keeps one process and a testable composition root while preserving future boundaries.
