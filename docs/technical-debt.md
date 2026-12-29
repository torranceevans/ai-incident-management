# Technical debt and operating limits

These open items cover the S01/S02 baseline and the Release 1 candidate
as of 2026-12-29. They do not assign features to a release. Close an entry only
with a linked decision or change and supporting verification. See the
[S01 record](verification.md) and [S02 evidence](s02-verification.md).

| Area | Current limit or risk | Evidence needed to reassess |
|---|---|---|
| Dependencies | Starlette 1.11.2 warns about HTTPX 0.29.0 in TestClient. The suite still passes. | A compatible locked client upgrade with API regression results and no suppressed warning. |
| Coverage | S02 had 44 misses in 371 statements. Final [verification](release-1.md) missed 100 of 1,098 statements including CLI entry points, startup and forced cleanup, transport failures and error handlers. Branch coverage is unknown. | Targeted failure tests and updated coverage with subprocesses included. |
| Runtime | Three synthetic Uvicorn services use localhost. The OS user and controls are trusted. Port preflight cannot reserve a port until startup. Docker Compose remains deferred. | Repeatable isolation, start, stop and recovery checks in any approved additional runtime. |
| Evidence | JSONL and stdout have no durability, retention or rotation guarantees. The lab and backend use separate emitters. | Approved retention, failure and recovery behavior tested against loss, duplication and rotation. |
| Reliability | Sequential calls have 750 ms per dependency and no overall deadline. A late payment result is possible after timeout. There is no retry, idempotency, reconciliation or durable transaction. | An approved failure policy and tests for uncertain outcomes before any real effects or retries. |
| Fault controls | File reads are synchronous. Reset is atomic per file only. In-flight requests can finish with the old mode. | Concurrent reset and in-flight behavior measured against an explicit contract. |
| AI isolation | Labels stay outside the tested context and retrieval corpus. The public answer key can still bias evaluation. The live case inputs were reviewed. Blinded leakage and adversarial assessments remain open. | Held-out cases and independent live input review against [ADR 0005](adr/0005-fault-controls-and-evaluation-boundary.md). |
| Production security | Local host, origin and JSON length checks cover a limited boundary. No application authentication, roles, TLS, global size limits or rate limiting. Health is liveness only. The project has no production readiness or dependency vulnerability assessment. | Security review and verified controls before any approved external exposure. Keep the current lab local. |
| Capacity | Single-run durations provide no load, concurrency or scalability guarantees. | A defined workload, repeatable measurements and approved performance criteria. |
| Ingestion | Completed files only. One rule result per trace. Minute windows split bursts. A busy host can exceed the 200 ms threshold. | Evaluate delayed and partial records, timing noise and concurrent replays. |
| Storage | Private local cluster trusts its OS owner. No migration history, recovery drill, backup policy or restricted application role. | Exercise recovery and least privilege before using a shared database. |
| Retrieval | Eight chunks, lexical hashing, possible collisions and vocabulary mismatch. No semantic retrieval claim. | Compare held-out query recall and citation quality with an approved alternative. |
| Investigation | Only the earliest trace informs a report. ID checks cannot establish semantic support. Pattern-based filtering is incomplete. Live reports sometimes give overlapping alternatives. An exploratory no-retrieval run missed latency. | Repeat the [live evaluation](ai-evaluation.md) on unseen cases with human review of alternative quality, grounding and recommendations. |
| Interface | Latest 100 incidents, first 20 traces per detail, latest report, manual refresh. One Chromium workflow and mobile width check. | Wider accessibility, cross-browser and concurrent operator coverage. |
| Operations | Linux host prerequisites and reusable caches. No hosted CI/CD, deployment or formal dependency vulnerability audit. | Verify target-specific provisioning, review dependencies and obtain approval before hosting. |
| Live limits | Local reservations persist per OS account. No central quota across workstations. Idle or failed attempts still consume their slot. | Reconcile provider billing and review a new allocation before any further paid batch. |
| Startup | Cold service imports have timed out under CPU pressure. The 60 s readiness allowance is separate from simulated incident timing. | Measure representative host capacity and cold starts. |
