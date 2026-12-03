"""HTTP boundary for liveness/readiness checks.

The health endpoint is intentionally free of side effects: it performs no
network calls, reads no user input beyond the path, and logs nothing about the
caller. Monitoring tools may poll it safely.
"""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.config import APP_VERSION, ENVIRONMENT
from backend.app.schemas.health import HealthResponse

router = APIRouter(prefix="/api", tags=["system"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness probe",
    description="Returns static service metadata. Performs no I/O and logs no caller data.",
)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="phishing-self-check",
        version=APP_VERSION,
        environment=ENVIRONMENT,
    )
