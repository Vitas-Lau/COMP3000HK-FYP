"""FastAPI application entry point for the Phishing Self-Check HK platform.

Architecture note (Sprint 0)
----------------------------
This module is deliberately thin: it composes routers and mounts the static
frontend, and nothing else. Feature logic belongs in:

* ``routers``   - HTTP boundary: validation, status codes, response models.
* ``services``  - use-case orchestration; depends on abstractions, not concretes.
* ``analyzers`` - pure, deterministic URL inspection (no network access).
* ``providers`` - adapters around external threat-intelligence APIs.

Keeping composition at the edge means every layer can be unit-tested without a
running server, and no layer needs to know how another is implemented.

Privacy-by-design rules (non-negotiable)
----------------------------------------
1. User-submitted URLs and email addresses MUST NOT be written to logs,
   analytics, databases, or error reports.
2. No password field may be added to any form, ever.
3. The backend MUST NOT fetch the HTML of a user-submitted URL. The service
   checks strings and queries threat-intelligence APIs; it never becomes a
   proxy that an attacker can point at internal hosts (SSRF).

See ``docs/phase2_project_initiation.md`` for the full threat model.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.app.config import APP_NAME, APP_VERSION
from backend.app.routers import health

# Repository root: backend/app/main.py -> backend/app -> backend -> <root>
BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"


def create_app() -> FastAPI:
    """Build the ASGI application.

    A factory (rather than a module-level side effect) keeps the app easy to
    instantiate with test settings and avoids import-order surprises.
    """
    application = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        description=(
            "Privacy-preserving phishing self-check and education platform for "
            "young people in Hong Kong. Sprint 0 skeleton: only /api/health is "
            "implemented."
        ),
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )

    application.include_router(health.router)

    # Static frontend (zero build step). Mounted last so it cannot shadow /api.
    if FRONTEND_DIR.is_dir():
        application.mount(
            "/",
            StaticFiles(directory=str(FRONTEND_DIR), html=True),
            name="frontend",
        )

    return application


app = create_app()
