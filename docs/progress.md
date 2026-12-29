# Delivery and mastery trackers

## Session checkpoint — 2026-12-29

- **Release 1 engineering acceptance passed for the local synthetic showcase.**
  Fresh verification passed 67 tests with 91% Python statement coverage.
- S01 and S02 remain accepted at `2580936`. Foundation `2715ca8`
  established [engineering instructions](../AGENTS.md).
- New credential handling landed in `a3e5cf5`. OpenAI is the primary live
  investigator. The default no-cost workflow and Ollama adapter remain.
  The [live evaluation](ai-evaluation.md) records measured usage, limitations,
  provider failures and the paired retrieval comparison.
- All four live reports were generated and persisted through Chromium.
  The healthy case produced no incident. See [engineering verification](release-1.md),
  [demo](demo.md) and [open risks](technical-debt.md).
- Stop at the Release 1 boundary. Preserve the local spending ledger.
  No further paid batch, deployment, Release 2 or Release 3 is authorized.
  Mastery requires independent demonstrations and remains unchanged.
- Reconcile Git main with the latest checkpoint below. Earlier next steps
  are historical.

## Release 1 checkpoint

Git history on main records the checkpoint messages below. The integrated
application baseline is `8b76eb0`. See [engineering validation](release-1.md)
for the later isolation test, verifier safeguard and release materials.

- Import approved release roadmap and correlate bounded S03 lab telemetry. Next — S04 PostgreSQL lifecycle.

- Persist S04 incident history and correlate S05 alerts transactionally. Next — S06 direct provider boundary.

- Add S06 schema validation and isolated offline and local model adapters. Next — S07 pgvector runbooks.

- Index original S07 runbooks and validate pgvector retrieval. Next — S08 and S09 grounded reports.

- Ground S08 and S09 investigations in PostgreSQL observations and cited runbooks. Next — S12 paired evaluation.

- Measure S12 offline grounding and replay the integrated synthetic incident demo. Next — S14 React console.

- Deliver S14 React incident workspace and exercise the full browser workflow. Next — S15 reproducibility and portfolio.

- Verify S15 local release candidate and document the outstanding live model gate. Next — Approve and verify a local model before closing the Release 1 gate.

- Store OpenAI credentials outside Git and verify private settings and the local keyring.
- Integrate bounded OpenAI Responses and evaluate Release 1 through the console.

## Engineering delivery

S01 is complete. Commits `ca443c3` and `2edff93` record the Python foundation
and [local verification](verification.md). All 12 original tests passed unchanged
during S02 integration.

**S02 engineering acceptance passed on 2026-12-28.** The owner authorized
acceptance on successful completion of the engineering checks. See the
[verification record](s02-verification.md) for measurements and limits.

| Step | Delivery evidence |
|---|---|
| S02.01 Repository audit | Confirmed the S01 base against live main and reviewed the delivery patch and working tree. |
| S02.02 Architecture | [ADR 0004](adr/0004-synthetic-distributed-lab.md) and [ADR 0005](adr/0005-fault-controls-and-evaluation-boundary.md) describe process and evidence boundaries. |
| S02.03 Services | Order, inventory and payment passed health and real loopback HTTP checks. |
| S02.04 Faults | Four scenarios recovered to 201 after reset without service restarts. |
| S02.05 Evidence | Correlation, per-service request IDs, status, error classification and timings verified in JSONL. |
| S02.06 Integration | 38 tests passed, including 26 lab tests. Locked sync, Ruff and strict mypy passed. |
| S02.07 Documentation | Updated the operator guide, architecture, verification results and coverage limits. |
| S02.08 Local acceptance | Verified CLI timeout, reset, shutdown and immediate restart. The S02 completion commit on main records delivery. |

## Release 1 technical mastery

All new competencies remain pending independent demonstration. See the
[walkthrough](reverse-engineering.md) for individual exercises.

| Scope | Independent demonstration required |
|---|---|
| S03–05 | Correlate a trace, test a database invariant and explain a rule boundary |
| S06–09 | Inspect a provider request, compare retrieval and defend a cited alternative |
| S12 | Evaluate an unseen case and explain limits of the ranking metric |
| S14 | Trace state through a failed request and restore a usable view |
| S15 | Reproduce the setup and diagnose a failure without exposing secrets |

## S01 technical mastery

| Competency | Status | Evidence |
|---|---|---|
| Python modules/packages | Introduced | Asked module vs. package |
| Dependency isolation | Demonstrated in discussion | Explained conflicts and environment isolation |
| PATH and activation | Practiced | Activated and verified executable location; requested explanations |
| uv and pip | Introduced | Compared tools and installed uv |
| Typing, Pydantic, configuration | Not started | Walkthrough pending |
| Async/FastAPI/lifecycle | Not started | Walkthrough pending |
| pytest, quality checks | Not started | Independent endpoint exercise pending |
| Git hygiene/architecture | Introduced | Previous Java Git work; Python commits and GitHub push practiced |

Delivery does not wait for mastery. For every competency, distinguish walkthrough from independent evidence.

## S02 technical mastery (separate from delivery)

| Competency | Status | Independent evidence required |
|---|---|---|
| Distributed process boundaries and HTTP | Pending | Explain order flow and demonstrate independent service requests |
| Sync workflow vs async I/O vs messaging | Pending | Explain await and why it is not a broker |
| Timeouts and retry tradeoffs | Pending | Diagnose late downstream 200 after upstream 504; explain uncertain outcomes |
| Partial failure and contract validation | Pending | Distinguish 503, timeout, malformed 200 and business rejection |
| Correlation and structured evidence | Pending | Trace one correlation ID across three services |
| Fault injection, reset and evaluation | Pending | Add and independently test a new fault without leaking answer keys |

As of 2026-12-28, all six S02 competencies still require independent evidence.
The automated checks and operator demonstration establish delivery only. The
[walkthrough and independent fault exercise](reverse-engineering.md) remain available.
No owner exercise was performed as part of engineering acceptance.
