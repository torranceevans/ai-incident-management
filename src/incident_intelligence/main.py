"""Composition root for the modular incident intelligence backend."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import RequestResponseEndpoint
from starlette.middleware.trustedhost import TrustedHostMiddleware

from incident_intelligence.api.routes.health import router as health_router
from incident_intelligence.core.config import Settings
from incident_intelligence.core.errors import internal_error
from incident_intelligence.core.logging import configure_logging
from incident_intelligence.incidents import router as incident_router
from incident_intelligence.investigate import provider_mode
from incident_intelligence.investigate import router as investigation_router


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        configure_logging(config.log_level)
        logger = structlog.get_logger()
        logger.info("application_started", environment=config.environment)
        try:
            yield
        finally:
            logger.info("application_stopped")

    # This service is local-only; production mode must not imply deploy readiness.
    app = FastAPI(
        title="AI Incident Management & Engineering Intelligence",
        version=version("ai-incident-management"),
        debug=False,
        lifespan=lifespan,
        docs_url="/docs" if config.environment != "production" else None,
        redoc_url=None,
        openapi_url="/openapi.json" if config.environment != "production" else None,
    )
    app.state.settings = config
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )
    dist = Path(__file__).resolve().parents[2] / "console" / "dist"
    if (dist / "index.html").is_file():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

        @app.get("/", include_in_schema=False)
        async def console() -> FileResponse:
            return FileResponse(
                dist / "index.html",
                headers={
                    "Content-Security-Policy": "default-src 'self'; "
                    "style-src 'self' 'unsafe-inline'; "
                    "frame-ancestors 'none'; base-uri 'none'; object-src 'none'"
                },
            )

    @app.middleware("http")
    async def request_context(request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Generate an internal ID rather than trusting an arbitrary inbound header.
        request_id = str(uuid4())
        request.state.request_id = request_id
        start = perf_counter()
        logger = structlog.get_logger().bind(request_id=request_id)
        result: Response
        try:
            # Browser writes require same-origin JSON. No CORS or arbitrary input uploads.
            if request.method == "POST":
                length = request.headers.get("content-length", "")
                if (
                    not length.isdigit()
                    or len(length) > 4
                    or int(length) > 2048
                    or "transfer-encoding" in request.headers
                ):
                    result = JSONResponse({"detail": "Invalid body length"}, status_code=413)
                elif request.headers.get("content-type", "").split(";")[
                    0
                ] != "application/json" or request.headers.get(
                    "origin", str(request.base_url).rstrip("/")
                ) != str(request.base_url).rstrip("/"):
                    result = JSONResponse({"detail": "Expected local JSON"}, status_code=403)
                else:
                    result = await call_next(request)
            else:
                result = await call_next(request)
        except Exception as exc:
            # Even exception messages may contain secrets; log only the type.
            logger.error("request_failed", error_type=type(exc).__name__)
            result = internal_error(request_id)

        result.headers["X-Request-ID"] = request_id
        logger.info(
            "request_completed",
            method=request.method,
            status_code=result.status_code,
            duration_ms=round((perf_counter() - start) * 1000, 2),
        )
        return result

    app.get("/api/investigation-mode")(provider_mode)
    app.include_router(health_router)
    app.include_router(incident_router)
    app.include_router(investigation_router)
    return app
