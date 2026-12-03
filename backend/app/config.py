"""Application configuration.

Sprint 0 keeps configuration deliberately small: no settings library and no
.env loader beyond the process environment. Secrets (threat-intelligence API
keys) are read only by the adapter that needs them and are never exposed
through the API or written to logs.
"""

from __future__ import annotations

import os

APP_NAME = "Phishing Self-Check HK"
APP_VERSION = "0.1.0"

_ALLOWED_ENVIRONMENTS = frozenset({"development", "test", "production"})
ENVIRONMENT = os.getenv("APP_ENV", "development")
if ENVIRONMENT not in _ALLOWED_ENVIRONMENTS:
    # Fail safe: an unrecognised value must not leak into responses.
    ENVIRONMENT = "development"
