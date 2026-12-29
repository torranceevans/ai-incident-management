# Release 1 delivery evidence

## Acceptance criteria fixed before evaluation

Apply [the roadmap](roadmap.md) gates. Healthy control produces zero alerts.
All four labeled S02 faults must be detected, correlated and persisted once.
Require valid transitions and immutable evidence. Reject all invalid citation
fixtures. Require the known mechanism in the top three for each supported case.
Measure retrieval Recall@2 (target 4/4 labeled queries), schema validity,
unsupported fact claims, detection and investigation latency with and without
retrieval. Use a separate evaluator. Record the provider mode and actual usage.
A local offline pass does not verify a live provider. Also require a clean setup,
real browser workflow, operational guide and public snapshot audit.

## Milestone checks

Each row records a successful `./scripts/verify.sh` run on Debian 13, Python 3.13.5,
uv 0.13.15 including lock, sync, pip check, Ruff, strict mypy, pytest with
subprocess coverage, cleanup and Git whitespace. The existing Starlette warning
is retained.


- S03 — 40 passed, 1 warning (51.46 s), 88% statements. Real lab trace with five bounded timing keys. Reject wrong sources, incomplete lines, extra fields and symlinks. Derived spans and metrics only, no collector export. Fixed a strict typing issue in the negative fixtures.

- S04–05 — 41 passed, 1 warning (41.45 s), 88% statements. PostgreSQL 17 with private socket verified transitions, rollback, replay and window boundaries. Four real HTTP faults classified with healthy controls. Latency instrumentation in detection CLI, measurements due in S12. See [ADR 0006](adr/0006-local-evidence.md).

- S06 — 44 passed (40.54 s), 89% statements. Verified deterministic adapter, refused fabricated references, redaction, invalid responses, timeout and one retry with HTTPX mock transport. Live local Ollama execution outstanding. No provider credentials or paid calls.

- S07 — 45 passed (40.03 s), 89% statements. Eight paragraph chunks, four held queries returned expected sources within two hits (4/4). Rejected altered records. Local 512-dimensional hashed lexical embeddings, exact cosine search. No hosted embeddings or semantic generalization claim.

- S08–09 — 46 passed (40.73 s), 89% statements. Tested missing retrieval, offline citation mapping, latest report durability, invalid provider configuration and failure isolation. Context restricted to first occurrence, 3500 serialized bytes and two retrieved chunks. No live model result.

- S12 baseline — 47 passed (51.64 s), 90% statements. See [measured paired results](ai-evaluation.md). Test case timestamps isolated from demo windows. Live LLM remains outside verified results.

- S14 — 49 passed (82.56 s), 91% statements. Real local Chromium, Uvicorn, pgvector and synthetic services verified filtering, keyboard selection, loading, citations, persistence, transition and mobile layout. Injected HTTP 503 for recovery only. Corrected wrapped status codes and repeated both console checks (22.22 s).
