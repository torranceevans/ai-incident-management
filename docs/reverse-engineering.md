# Reverse-engineering walkthrough

Start in pyproject.toml: distinguish project metadata, dependency groups, the generated lock, and the package install. Compare Maven POM, test scope and classpath with uv, .venv and Python imports. Then trace the startup command: uv selects Python and installed dependencies, Uvicorn calls create_app, Settings validates environment values, FastAPI runs lifespan. A GET /health executes request_context, the router, a typed Pydantic response and serialization; middleware attaches X-Request-ID and writes the JSON event. Review core/errors.py and the forced-failure test to see why raw exceptions do not reach clients. Logs are operational evidence, not yet persisted audit records.

Alternative choices and tradeoffs are in the ADRs. Examine tests/integration/test_api.py alongside the routes, and tests/unit/test_config.py alongside config. Unit tests isolate setting validation; TestClient integrates routing, middleware, serialization and lifespan without a real socket.

## Independent exercise (not started)

Add GET /version with a typed response containing only the installed version, then add a contract test. Explain where the route and schema belong and how the app factory registers the router. Run the tests and defend why this endpoint is not a readiness check. Work one action at a time with mentor hints; do not mark demonstrated until the owner independently completes and explains it. No learning exercise blocks delivery.
