# AI Incident Management & Engineering Intelligence

This project simulates distributed-system incidents for investigation. The S01 backend foundation and S02 synthetic incident lab have passed local engineering acceptance. Telemetry ingestion, incident detection and AI investigation remain future work.

## Requirements
- Python 3.13.5 and uv (developed against uv 0.13.15)
- Git
- Network access to Python package repositories for first setup

## Local setup

From the existing project directory:
```bash
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked uvicorn incident_intelligence.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

uv manages the project .venv and may remove undeclared packages during synchronization. No activation is required with uv run.

Open http://127.0.0.1:8000/docs or test:
```bash
curl -i http://127.0.0.1:8000/health
```
Expect HTTP 200, JSON status "ok", service/version and X-Request-ID. Health is liveness only, not readiness.

Optional configuration: copy .env.example to .env. Environment variables override file values. Invalid supported settings cause startup failure. Keep real credentials out of Git. No real credentials are needed in S01. Local use only; do not expose beyond localhost. Production mode hides docs but does not provide authentication, TLS, or deployment readiness.

## Quality checks

Run the commands above plus `uv run --locked pytest --cov=incident_intelligence --cov-report=term-missing`. The [S01 checks](docs/verification.md) use in-process ASGI requests. The [S02 checks](docs/s02-verification.md) also launch three Uvicorn subprocesses and require local loopback sockets. Coverage includes these subprocesses. The operator CLI smoke test is separate.

## Synthetic distributed lab (S02)

From the repository root:
```bash
uv run --locked python -m incident_intelligence.lab.run
```
Three independent localhost services (order 8001, inventory 8002, payment 8003) communicate over real HTTP. The existing incident API on port 8000 is separate. Use a second terminal for the healthy request, reproducible faults and reset. See [operator guide](docs/incident-lab.md), [architecture](docs/architecture.md) and [verification](docs/s02-verification.md). No Docker is required for the verified process-based lab. The launcher records JSONL logs under .lab-evidence/; Ctrl+C stops it. Do not expose the lab remotely.

## Git

The existing repository is on main and has an origin remote. Review `git status --short` and `git diff` after applying changes. Verify locally before staging, committing and pushing. Never stage virtual environments, real .env files, control files, caches or runtime logs. No reinitialization is necessary.

## Repository map

- src/incident_intelligence/main.py: app factory, lifespan and HTTP request boundary
- core/config.py: validated settings; core/logging.py: JSON events; core/errors.py: safe error responses
- api/routes/health.py and schemas/health.py: typed liveness contract
- tests/unit and tests/integration: configuration and API contracts
- src/incident_intelligence/lab/: contracts, independent service factories, HTTP orchestration, JSON evidence, local controls and process launcher
- tests/lab/: unit and real-network integration tests
- evaluation/s02/: evaluator-only synthetic ground truth (never use as AI investigation input)
- docs/incident-lab.md and docs/s02-verification.md: operator guide and observed verification
- docs/architecture.md, docs/adr: boundaries and decisions
- docs/verification.md, docs/progress.md, docs/reverse-engineering.md: evidence, tracking and learning

AI-assisted implementation; owner must independently demonstrate the competencies before claiming mastery.
