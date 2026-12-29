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

Each entry records a successful `./scripts/verify.sh` run on Debian 13, Python 3.13.5,
uv 0.13.15 including lock, sync, pip check, Ruff, strict mypy, pytest with
subprocess coverage, cleanup and Git whitespace. The existing Starlette warning
is retained.


- S03 — 40 passed, 1 warning (51.46 s), 88% statements. Real lab trace with five bounded timing keys. Reject wrong sources, incomplete lines, extra fields and symlinks. Derived spans and metrics only, no collector export. Fixed a strict typing issue in the negative fixtures.

- S04–05 — 41 passed, 1 warning (41.45 s), 88% statements. PostgreSQL 17 with private socket verified transitions, rollback, replay and window boundaries. Four real HTTP faults classified with healthy controls. Latency instrumentation in detection CLI, measurements due in S12. See [ADR 0006](adr/0006-local-evidence.md).

- S06 — 44 passed (40.54 s), 89% statements. Verified deterministic adapter, refused fabricated references, redaction, invalid responses, timeout and one retry with HTTPX mock transport. Live local Ollama execution outstanding. No provider credentials or paid calls.

- S07 — 45 passed (40.03 s), 89% statements. Eight paragraph chunks, four held queries returned expected sources within two hits (4/4). Rejected altered records. Local 512-dimensional hashed lexical embeddings, exact cosine search. No hosted embeddings or semantic generalization claim.

- S08–09 — 46 passed (40.73 s), 89% statements. Tested missing retrieval, offline citation mapping, latest report durability, invalid provider configuration and failure isolation. Context restricted to first occurrence, 3500 serialized bytes and two retrieved chunks. No live model result.

- S12 baseline — 47 passed (51.64 s), 90% statements. See [measured paired results](ai-evaluation.md). The evaluator selects the current trace explicitly when incidents share the browser demo window. Live LLM remains outside verified results.

- S14 — 49 passed (82.56 s), 91% statements. Real local Chromium, Uvicorn, pgvector and synthetic services verified filtering, keyboard selection, loading, citations, persistence, transition and mobile layout. Injected HTTP 503 for recovery only. Corrected wrapped status codes and repeated both console checks (22.22 s).

## Release 1 acceptance review • December 28, 2026

**Candidate only. Live model verification remains open.** The approved
[roadmap](roadmap.md) calls for separate live and fallback evidence.
No model was configured, the Ollama executable was absent and no listener
answered at 127.0.0.1:11434. No weights were downloaded or credentials used
for inference. No hosting, paid service or subsequent release is included.

| Gate | Observed outcome |
|---|---|
| Reproduce and correlate | Real loopback orders, per-service UUIDs, timestamps, durations and late completion under one correlation. Healthy, unavailable, timeout, malformed response and slow cases replayed. |
| Detect and persist | PostgreSQL 17, pgvector, private Unix socket. Four fault alerts, zero healthy alerts. Verified duplicate and conflicting replay, minute boundaries, transition history and invalid state rejection. |
| Knowledge and hypotheses | Four labeled queries found their target within two hits. Eight offline reports, with and without retrieval. Observable mechanism first in all eight. All 16 fact references resolved. Eight planted false support IDs rejected. [Measurements and limits](ai-evaluation.md). |
| Model boundary | Mocked direct HTTP transport, actual request projection and schema validation. An unknown support ID produced 502 and left the saved report intact. Actual inference, token use, timing, quality and cost are unverified. |
| Console | Built React application, real headless Chromium and Uvicorn. Filter, keyboard selection, progress display, report, evidence navigation, acknowledge, reload, resolve and narrow viewport. Recovery uses one simulated 503. |
| Security checks | Rejected unsupported telemetry, altered corpus results, unsafe references, untrusted Host, cross-origin POST, oversized and non-JSON writes. Evaluator fixture unavailable by HTTP. Local safeguards only. |
| Reproducibility | Fresh local Git clone of `8b76eb0`, the application baseline, with `CI=true UV_LINK_MODE=copy ./scripts/verify.sh`. New virtual environment, npm install, build and temporary database. 49 passed, 1 warning in 116.12 s, 91% statements. Clean tree after shutdown. The host already had system prerequisites and reusable caches. |
| Delivery | [Demo and runbook](demo.md), [case study](case-study.md), [consulting brief](consulting.md), [interview and career drafts](interview.md), [walkthrough](reverse-engineering.md) and [open debt](technical-debt.md). |

### Remaining live gate

With an approved locally installed model and sufficient host resources, exercise
the real API and browser workflow. Check provider identity, serialized inputs,
validated alternatives, supporting and contradicting IDs, persistence, token
counts and duration. Repeat the labeled baseline and retrieval comparison
using real outputs, score the observable mechanisms and unsupported assertions
independently, record failures and revisit the gate. Offline template rankings
cannot substitute for these results. No Release 2 or Release 3 work has begun.

### S15 verification

A local, offline detect-secrets 1.5.0 scan of the proposed public tree found
no matches. Checked tracked and new paths, executable modes, local Markdown
links and common credential and home-path patterns. The only binary addition
is a reviewed Chromium capture of synthetic records with no PNG text or EXIF
chunks. Dependency installations, logs, database and generated bundles remain
outside Git. This review cannot guarantee absence of sensitive material or
establish dependency security.

The candidate adds one provider isolation test and preserves the verifier's
scratch directory if database shutdown fails. In one working-copy run, the
browser subprocess exceeded its 100 s limit during a long host pause. The
other 49 tests passed. The verifier failed and stopped its database. Repeated
the full suite without relaxing the timeout or skipping the test.

- S15 — `CI=true ./scripts/verify.sh` passed. 50 tests passed in 80.11 s, one existing Starlette deprecation warning, 791/874 statements covered (91%). Lock, sync, compatibility, Ruff lint and formatting, strict mypy (36 files), locked npm install, TypeScript, bundle, database migrations, Chromium, paired offline evaluation, Git whitespace and normal shutdown passed. The four fault ingestion times ranged from 20.77 to 37.56 ms under coverage. No live inference was measured.
