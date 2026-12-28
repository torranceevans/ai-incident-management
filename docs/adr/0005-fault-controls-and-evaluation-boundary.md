# ADR 0005 — Separate operator controls, observations and ground truth

Implemented and verified locally for S02 on 2026-12-28.

Inject deterministic faults through local files under .lab-control/ (or operator-chosen
LAB_CONTROL_DIR). A validated CLI writes each file through same-directory atomic replace.
Each downstream reads its own mode at request start; missing files mean healthy. Reset
sets both to healthy; it does not cancel an already-running request. Reset is atomic per
file, not a multi-service transaction. Startup resets controls and creates a separate
run-specific evidence directory. No HTTP fault-control endpoint, no arbitrary commands,
and no use of production data. Treat the operating-system user and local files as trusted.

The fault labels and known root causes live in evaluation/s02/ground_truth.json and
operator-only docs/tests/source. Runtime JSON events contain observed status, timings,
request/correlation IDs, operation and peer, and bounded observed error classifications.
They do not contain mode/scenario IDs, payloads, raw downstream response bodies, exception
messages, or ground-truth labels. Operator CLI output and subprocess stderr are not
investigation inputs. The catalog is an evaluator's fixture, not an investigation source.

S03 must ingest only selected service JSONL evidence files and validate schemas, not
recursively index this repository. RAG must use a curated runbook corpus that excludes
evaluation/, tests/, fault injection source, operator commands/docs, and control files.
Never expose the answer key via a tool or context builder. Public repository visibility
means this is logical separation, not secret access control; future blinded evaluation
should use a separately held dataset and unseen faults. No AI retrieval is implemented
in S02, so end-to-end leakage prevention is not yet verified.

Alternatives: request header selecting a fault (would expose the answer in traffic),
HTTP admin endpoints (unnecessary attack surface), restarting all services for every
fault (less useful for demonstrating recovery). The local control plane allows live
injection and reset without process restart while keeping operational evidence distinct.
