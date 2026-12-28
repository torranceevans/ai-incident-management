# S01 engineering verification — 2026-12-22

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

## Defects found and resolved
- Initial uv lock download timed out on a dependency. Retried with longer timeout and succeeded.
- Initial mypy run flagged three unsupported keyword arguments in tests. Tests now isolate cwd/environment using an autouse fixture and call Settings normally; all type checks pass.

## Known limitations / technical debt
- Starlette 1.11.2 emits a TestClient deprecation warning for httpx 0.29.0, recommending httpx2. Retained the approved HTTPX test dependency; tests currently pass. Review compatible test-client migration during the next dependency update. No warnings suppressed.
- Fresh installation reused the package cache; a totally cold network install was not repeated. Dependency vulnerability scanning was not performed; a lock is not a security audit.
- Health is liveness only. No incident data store, authentication, cross-service tracing, persistence, rate limiting, or AI workflows yet. Logging and errors are scoped to this local nonstreaming baseline.
- The original workspace run did not verify the Chromebook environment. See the local results below.
- Owner technical mastery remains a separate track.

The local verification below closed the S01 integration gate.

## Chromebook verification — 2026-12-22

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
