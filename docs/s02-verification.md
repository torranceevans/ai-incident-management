# S02 engineering acceptance — 2026-12-28

The locked local checks and operator workflow passed on Debian 13 (x86_64).
The owner granted acceptance conditional on successful engineering verification.
The S01 backend and its tests are unchanged from `2edff93`. Delivery and individual
learning are tracked separately in [progress](progress.md).

## Locked verification

Python 3.13.5, uv 0.13.15, pytest 9.2.0, pytest-cov 7.1.0 and coverage 7.18.0.
The lab uses FastAPI 0.168.4, HTTPX 0.29.0, Pydantic 2.14.4 and Uvicorn 0.58.0.
HTTPX moved from the development group to runtime without changing pinned versions.

| Command | Observed result (all exited 0) |
|---|---|
| `uv lock --check` | Resolved 35 packages |
| `uv sync --locked` | Resolved 35 packages and rebuilt the local editable package |
| `uv pip check` | Checked 35 packages, all compatible |
| `uv run --locked pytest -q -s` | 38 passed, 1 warning in 29.80 s |
| `uv run --locked ruff check .` | All checks passed |
| `uv run --locked ruff format --check .` | 35 files already formatted |
| `uv run --locked mypy` | No issues in 23 source files, strict mode |
| `uv run --locked pytest --cov=incident_intelligence --cov-report=term-missing` | 38 passed, 1 warning in 33.56 s. 327 of 371 statements covered (88%) |

The suite ran 5 configuration and 7 API regressions from S01, 20 lab unit tests,
5 HTTP scenarios and 1 POSIX port reuse test. All ran locally. Starlette 1.11.2
warned that HTTPX support in TestClient is deprecated. Review client compatibility
during the next dependency update. No warning was suppressed.

The December 22 candidate had passed 30 tests on alternate packages. Its environment
lacked structlog, locked installation and static analysis. The December 28 runs above
close those gaps using the project environment. This was a local sync with package
cache access. A cold network install and dependency vulnerability audit were outside
this verification.

## Real HTTP results

Each scenario used three independent Uvicorn processes on loopback. These timings
are single observations from the locked test run. They do not define latency targets.

| Scenario | Order HTTP | Downstream observation | Dependency ms | Order ms | After reset |
|---|---:|---|---:|---:|---:|
| S00 healthy | 201 | Inventory 200, payment 200 | — | — | — |
| S01 inventory unavailable | 502 | Inventory 503, no payment call | 33.16 | 43.90 | 201 |
| S02 payment timeout | 504 | Payment handler returned 200 late | 751.81 | 778.77 | 201 |
| S03 malformed payment | 502 | Payment 200 failed contract validation | 8.85 | 18.76 | 201 |
| S04 slow inventory | 201 | Inventory 200 after a delay | 264.31 | 283.98 | 201 |

Each fault test first verified a healthy order, checked one attempt for the affected
dependency, inspected service logs, reset the controls and verified recovery without
restarting. Additional assertions covered 409 business rejection, 422 validation,
correlation and request IDs, and exclusion of payload and fault labels from events.

### Independent operator check

The [operator commands](incident-lab.md) ran through `uv run --locked` against the
repository, with an isolated temporary working directory for controls and evidence.
The launcher and control CLI ran in separate processes on the same machine.

1. Checked all three health endpoints on ports 8001–8003 and submitted a healthy order (201).
2. Ran `set payment timeout`. Order returned 504. The order log classified the
   dependency failure as `timeout`. Inventory returned 200 and payment recorded a
   late 200. Handler completion cannot establish delivery to a client that timed out.
3. Ran `reset` and received 201 with the same three service processes. Each order
   had a fresh correlation UUID shared across three JSONL logs and three distinct
   request UUIDs. The order request ID matched the response header.
4. Sent SIGINT and checked process exit and listener closure. Immediately restarted
   on the same ports, stopped the launcher again and confirmed no lab processes
   or listeners remained. Both final launches exited 0.

## Findings and fixes

- A first group interrupt printed `Lab stopped.` but the uv command returned 130.
  The listeners had closed. A raw bind check still failed on two ports with Linux
  error 98. A regression test reproduced the launcher's rejection of a connection
  in TIME_WAIT after the server had closed. The POSIX probe now matches Uvicorn's
  address reuse setting. The test checks both rejection of a live listener and
  successful reuse after close. The live restart above verified the fix.
- The original parent-only coverage run reported 60% (221/369), including 0% for
  the downstream module despite real HTTP traffic. Coverage now instruments
  subprocesses and saves data on SIGTERM. The final result includes the downstream
  module (36/36) and order module (64/67). The operator smoke run is separate.
  The 44 missed statements include CLI entry points, startup failures, forced
  cleanup, transport failures and some error handlers. Statement coverage leaves
  branch, timing, concurrency and load behavior unmeasured.

## Limits and technical debt

- The lab trusts the local OS user, binds only to loopback and uses synthetic data.
  There is no authentication or global body size limit. A UUID provides correlation
  only. Port checks cannot reserve a port between probing and service startup.
- Order calls inventory then payment with a 750 ms budget per dependency. There
  is no end-to-end deadline, retry, idempotency, compensation, durable order state,
  stock reservation, real payment, message broker or container deployment.
- Controls use synchronous local file reads. Each file is replaced atomically.
  Reset spans two files and in-flight requests can complete under the old settings.
- The lab's JSONL emitter is separate from the backend's structlog configuration.
  There is no log rotation, durable audit store or telemetry ingestion. Only
  validated service evidence should enter any future investigation context.
  Exclude the public evaluator fixture, operator controls, source, tests and
  stderr. The current separation is logical and no AI pipeline has been tested.

## Release checks

A clean export of the staged project, without Git metadata, the existing virtual
environment or project caches, installed 34 packages with `uv sync --locked`.
uv copied packages across filesystems using the available package cache.
The fresh environment passed 38 tests in 27.11 s with the same warning.
Ruff lint, formatting and strict mypy also passed.

The staged review accounted for 22 changed paths and 41 files in the resulting
tree. `git diff --cached --check` passed. An offline detect-secrets 1.5.0 scan
reported no findings. Additional pattern checks flagged two synthetic test inputs,
which were reviewed. No credentials, private data, control files, runtime logs,
delivery archives or caches were identified for publication. This review covers
the proposed tree, with no claim about historical commits.

The publication check compares `git rev-parse HEAD` to the live hash from
`git ls-remote origin refs/heads/main` after a normal push.
