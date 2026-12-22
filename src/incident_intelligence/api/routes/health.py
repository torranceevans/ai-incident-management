from importlib.metadata import version

from fastapi import APIRouter

from incident_intelligence.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness only: this does not test a database or an AI provider."""
    return HealthResponse(
        status="ok",
        service="ai-incident-management",
        version=version("ai-incident-management"),
    )
