# AI Incident Management & Engineering Intelligence

Production-oriented portfolio project for evidence-grounded investigation of synthetic distributed-system incidents. This is the S01 foundation only; it does not yet detect incidents or call an AI provider.

## Requirements
- Python 3.13.5 and uv (developed against uv 0.13.15)
- Git
- Network access to Python package repositories for first setup

## Local setup

From the existing project directory, after extracting the source bundle:
```bash
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked uvicorn incident_intelligence.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

uv uses the existing project .venv; it synchronizes installed dependencies, so manually installed packages outside the declaration may be removed. The reported Chromebook environment was empty except for .venv. No activation is required with uv run.

Open http://127.0.0.1:8000/docs or test:
```bash
curl -i http://127.0.0.1:8000/health
```
Expect HTTP 200, JSON status "ok", service/version and X-Request-ID. Health is liveness only, not readiness.

Optional configuration: copy .env.example to .env. Environment variables override file values. Invalid supported settings cause startup failure. Keep real credentials out of Git. No real credentials are needed in S01. Local use only; do not expose beyond localhost. Production mode hides docs but does not provide authentication, TLS, or deployment readiness.

## Quality checks

Run the commands above plus `uv run --locked pytest --cov=incident_intelligence --cov-report=term-missing`. Results are recorded in docs/verification.md. Tests use in-process ASGI requests; the live server smoke check is tracked separately.

## Git

After local verification:
```bash
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Establish Python engineering foundation"
```
Review the staged changes before committing; .venv, real .env, caches and logs must not be staged. Do not push to a remote until it is selected.

## Repository map

- src/incident_intelligence/main.py: app factory, lifespan and HTTP request boundary
- core/config.py: validated settings; core/logging.py: JSON events; core/errors.py: safe error responses
- api/routes/health.py and schemas/health.py: typed liveness contract
- tests/unit and tests/integration: configuration and API contracts
- docs/architecture.md, docs/adr: boundaries and decisions
- docs/verification.md, docs/progress.md, docs/reverse-engineering.md: evidence, tracking and learning

AI-assisted implementation; owner must independently demonstrate the competencies before claiming mastery.
