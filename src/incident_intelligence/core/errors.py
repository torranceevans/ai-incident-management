"""Safe client-facing unexpected-error response."""

from fastapi.responses import JSONResponse


def internal_error(request_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
    )
