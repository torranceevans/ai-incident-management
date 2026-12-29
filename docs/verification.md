# Engineering verification

## Release 1 verification

The [final release gate](release-1.md) passed 67 checks with one Starlette
warning and 91% Python statement coverage on 2026-12-29.

[Live evaluation](ai-evaluation.md) and [the operational guide](demo.md)
cover the separate, explicitly paid checks. The normal verifier never enables
OpenAI. It uses mock transport for the HTTP contract and an isolated ledger
for concurrent reservation tests.

See [engineering results](release-1.md), [AI evaluation](ai-evaluation.md) and
[setup and recovery](demo.md). The S01 and S02 records below describe earlier
snapshots. Use the full entry point for current tests. A plain pytest invocation
does not provision the isolated database or build the console.

### OpenAI credential preparation

The [local helper](demo.md#optional-openai-credential-setup) was exercised on
Debian with a masked Zenity dialog and a separate local read-back check.
An initial desktop prompt closed without saving. A disposable Secret Service
entry also passed a synthetic write, read and removal test. Only local storage
and format were checked. The credential setup step made no API requests. Subsequent paid verification
is documented separately.

The verifier unsets provider variables before running tools and checks
Git exclusions for local environment files. Synthetic credential tests cover
environment precedence, optional startup, private settings serialization,
HTTP and log output, helper failure, cancellation and keyring pipes. The
lab launcher removes `OPENAI_API_KEY` from the worker environment.

On 2026-12-28 an initial full run timed out starting the inventory outage
fixture. With unchanged deadlines, `npm_config_prefer_offline=true ./scripts/verify.sh`
passed all 55 tests in 75.95 seconds with the existing Starlette warning and
90% statement coverage (835/925). Ruff, strict mypy, TypeScript, PostgreSQL,
Chromium, offline evaluation, whitespace and shutdown checks passed.

## Repository entry point

Run [`./scripts/verify.sh`](../scripts/verify.sh) in a Git checkout with Linux,
Bash, `setsid`, Git, uv, PostgreSQL 17 with pgvector, Node 20, npm and Chromium.
It locates the project from the script path. The lock
and the existing project configuration supply the Python tools. Synchronization
may change the project virtual environment. An initial install needs package
network access or a populated cache.

| Stage | What runs |
|---|---|
| Environment | `uv lock --check`, `uv sync --locked`, then `uv pip check` inside the locked environment |
| Static checks | Locked Ruff lint, Ruff format check and strict mypy |
| Frontend | Locked npm install with lifecycle scripts disabled, strict TypeScript, bundled local React assets |
| Storage | Create a private PostgreSQL cluster, apply SQL migrations and enable pgvector |
| Tests and coverage | Loopback bind check, then one full locked pytest collection with verbose scenario names, application statement coverage and missing lines |
| Git | Whitespace validation for both staged and unstaged tracked changes. Stage intended new files explicitly before the final check. |

The verifier exits nonzero on failure. S01 API checks use in-process ASGI.
S02 tests start three real Uvicorn processes on temporary loopback ports with
synthetic inventory and payment logic. They cover healthy orders, business
rejection, faults, evidence and recovery. The separate [operator CLI exercise](incident-lab.md)
remains a milestone check when launcher or control behavior changes.

The browser test seeds the database with real HTTP scenarios and opens a
loopback Uvicorn API in headless Chromium. It delays a request and injects one
503 to verify recovery. The evaluation compares retrieval on and off using a
deterministic investigator. The verifier unsets `INCIDENT_LOCAL_MODEL`, `INCIDENT_PROVIDER` and
`OPENAI_API_KEY`. The React test uses the deterministic adapter. No live
inference occurs in CI.

The lab fixture owns normal service shutdown. The verifier uses a private process
group and temporary directories for pytest and coverage data. On interruption it
stops only its own group and database and removes its scratch directory. A failed
database shutdown preserves the scratch path for recovery and fails the run.
The script neither
stages nor publishes changes. Audit the full candidate tree separately before
publication, including untracked files and secrets.

## Foundation verification — 2026-12-28

On Debian 13 with Python 3.13.5 and uv 0.13.15, the entry point passed from
outside the checkout. The lock resolved 35 packages. Compatibility, Ruff lint,
formatting (38 files), strict mypy (23 source files) and Git whitespace checks
passed. The full run passed **38 tests** in 33.34 s with one existing Starlette warning
and **88% statement coverage** (327/371). The [S02 report](s02-verification.md)
describes the scenario boundaries and the [debt register](technical-debt.md)
tracks the gaps.

A deliberately stale lock in a disposable copy caused exit 1 before sync and
left that lock untouched. Interrupting a run with SIGTERM while three workers
were active produced exit 143, no success message, no live workers and no
remaining verifier scratch directory. No application behavior changed.

## Extending verification

Use `CI=true ./scripts/verify.sh` as the smoke check on a provisioned Linux
runner. Initial registry access or package caches are required. This replaces
the project dependency installations. Keep additional checks in the same
collection or add named stages with explicit prerequisites, timeouts and
cleanup. Document any mocks or skipped checks and keep inference opt-in.

## S01 engineering verification — 2026-12-22

Environment: separate Linux x86_64 AI coding workspace, CPython 3.13.5, uv 0.13.15. The user's Chromebook was not accessed or modified. All application dependencies in uv.lock were resolved and installed. No network AI calls, database or public deployment.

| Check | Command / evidence | Result |
|---|---|---|
| Dependency lock | uv lock --check | Exit 0; 35 resolved packages |
| Dependency install | uv sync --python /usr/bin/python3.13 | Exit 0; 34 installed packages |
| Test suite | uv run --locked pytest --cov=incident_intelligence --cov-report=term-missing | Exit 0; 12 passed, 1 warning; 66/66 executable statements covered |
| Lint | uv run --locked ruff check . | Exit 0; all checks passed |
| Format | uv run --locked ruff format --check . | Exit 0; 21 files already formatted |
| Types | uv run --locked mypy | Exit 0; 14 source files, no issues |
| Fresh checkout equivalent | Copied source without .venv/caches into new directory; uv sync --locked | Exit 0; new isolated environment, using existing package download cache |
| Fresh checks | uv run --locked pytest; ruff check .; ruff format --check .; mypy (each through uv run --locked) | All exit 0; 12 tests passed, 1 warning |
| Git ignore | git init -b main; git add .; git check-ignore .venv .env | Exit 0; both ignored and reviewed staged source listing; scratch only, no user repo initialized |
| Live HTTP | uv run --locked uvicorn incident_intelligence.main:create_app --factory --host 127.0.0.1 --port 18742 --no-access-log; curl /health | HTTP 200, JSON exact expected contract, generated X-Request-ID and matching JSON request log |

Test scope: settings defaults, environment override, .env precedence, two invalid setting cases; API health contract, independent generated IDs, missing route, OpenAPI, disabled production docs, safe exception response and no raw exception details in logs, request event without query values. Coverage is line/statement coverage of the small S01 package, not branch coverage or production reliability.

Live response:
```json
{"status":"ok","service":"ai-incident-management","version":"0.1.0"}
```

### Defects found and resolved
- Initial uv lock download timed out on a dependency. Retried with longer timeout and succeeded.
- Initial mypy run flagged three unsupported keyword arguments in tests. Tests now isolate cwd/environment using an autouse fixture and call Settings normally; all type checks pass.

### Known limitations / technical debt
- Starlette 1.11.2 emits a TestClient deprecation warning for httpx 0.29.0, recommending httpx2. Retained the approved HTTPX test dependency; tests currently pass. Review compatible test-client migration during the next dependency update. No warnings suppressed.
- Fresh installation reused the package cache; a totally cold network install was not repeated. Dependency vulnerability scanning was not performed; a lock is not a security audit.
- Health is liveness only. No incident data store, authentication, cross-service tracing, persistence, rate limiting, or AI workflows yet. Logging and errors are scoped to this local nonstreaming baseline.
- The original workspace run did not verify the Chromebook environment. See the local results below.
- Owner technical mastery remains a separate track.

The local verification below closed the S01 integration gate.

### Chromebook verification — 2026-12-22

- Locked dependency installation: passed.
- Automated tests: 12 passed, 1 known deprecation warning.
- Ruff linting: passed.
- Ruff formatting: 22 files compliant.
- mypy: no issues found in 14 source files.
- Application startup: passed.
- GET /health: HTTP 200 OK with valid request ID.
- Initial Git commit: ca443c3.
- Working tree following initial commit: clean.

Local engineering verification is complete.
Technical mastery is tracked separately.

## S02 integration — 2026-12-28

The [S02 verification report](s02-verification.md) records locked local checks, live
HTTP scenarios, coverage scope and remaining limitations. All 12 S01 tests passed
unchanged alongside the lab tests. The original S01 coverage figure covers only
the package as it existed on December 22.
