"""Composition root for the modular incident intelligence backend."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version
from time import perf_counter
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request, Response
from starlette.middleware.base import RequestResponseEndpoint

from incident_intelligence.api.routes.health import router as health_router
from incident_intelligence.core.config import Settings
from incident_intelligence.core.errors import internal_error
from incident_intelligence.core.logging import configure_logging
from incident_intelligence.incidents import router as incident_router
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

    @app.middleware("http")
    async def request_context(request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Generate an internal ID rather than trusting an arbitrary inbound header.
        request_id = str(uuid4())
        request.state.request_id = request_id
        start = perf_counter()
        logger = structlog.get_logger().bind(request_id=request_id)
        try:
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

    app.include_router(health_router)
    app.include_router(incident_router)
    app.include_router(investigation_router)
    return app
