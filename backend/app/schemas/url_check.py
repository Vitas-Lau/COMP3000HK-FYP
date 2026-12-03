"""Request/response contracts for the URL risk checker (RQ2).

Privacy notes
-------------
* The request model accepts a URL and nothing else: no email, no user ID, no
  device fingerprint.
* The response deliberately does NOT echo the submitted URL, so it cannot be
  copied into analytics, browser history exports or shared screenshots by the
  application itself.
* Validation errors are raised as generic messages; the submitted value must
  not be included in logs or error payloads.
"""

from __future__ import annotations

from enum import Enum
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RiskLevel(str, Enum):
    """Coarse, user-facing risk bands. Deliberately not a probability."""

    UNKNOWN = "unknown"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Reason(BaseModel):
    """One human-readable explanation, rendered through an i18n message key."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(max_length=64)
    message_key: str = Field(max_length=128)
    weight: float = 0.0


class ProviderSummary(BaseModel):
    """Per-provider outcome, without vendor-specific payloads or URLs."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str
    status: str


class UrlCheckRequest(BaseModel):
    """A single URL to inspect.

    ``extra="forbid"`` prevents clients from smuggling additional personal data
    into the request where it might later be logged by accident.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    url: str = Field(min_length=8, max_length=2048)

    @field_validator("url")
    @classmethod
    def _must_be_absolute_http_url(cls, value: str) -> str:
        parts = urlsplit(value)
        if parts.scheme.lower() not in {"http", "https"}:
            raise ValueError("Only http and https URLs are accepted.")
        if not parts.hostname or "." not in parts.hostname:
            raise ValueError("URL must contain a resolvable-looking hostname.")
        if "@" in parts.netloc:
            # Userinfo can disguise the real host (https://trusted.com@evil.tld).
            raise ValueError("URLs containing userinfo are not accepted.")
        return value


class UrlCheckResponse(BaseModel):
    """Explainable verdict returned to the browser."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    risk_level: RiskLevel
    score: int = Field(ge=0, le=100)
    reasons: list[Reason]
    provider_summary: list[ProviderSummary]
    disclaimer_key: str = "disclaimer.estimate"
