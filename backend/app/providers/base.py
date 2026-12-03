"""Domain contracts for threat-intelligence providers (Adapter Pattern).

Every external service (Google Safe Browsing, PhishTank, URLhaus, ...) speaks a
different dialect. The application only understands ``ThreatIntelResult``, so
each vendor gets a thin adapter that translates its response into this shape.
Changing vendor, adding a fallback, or faking a provider in tests then requires
no change to the service layer.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar


class ProviderStatus(str, Enum):
    """Normalised verdict, independent of vendor vocabulary."""

    CLEAN = "clean"
    MALICIOUS = "malicious"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class ThreatIntelResult:
    """Vendor-neutral lookup result.

    ``detail`` is for developers and must never contain the submitted URL,
    API keys, or raw vendor payloads.
    """

    provider: str
    status: ProviderStatus
    detail: str = ""


class ThreatIntelProvider(ABC):
    """Port implemented by each threat-intelligence adapter."""

    name: ClassVar[str]

    @abstractmethod
    def lookup(self, url: str) -> ThreatIntelResult:
        """Check one URL. Must never raise: return UNAVAILABLE on failure."""
        raise NotImplementedError


class NullThreatIntelProvider(ThreatIntelProvider):
    """No-op provider used in Sprint 0 and in tests.

    It performs no network I/O and always reports ``unknown``. This is the
    safe default: absence of a configured provider must never be presented to
    the user as evidence that a URL is clean.
    """

    name = "null"

    def lookup(self, url: str) -> ThreatIntelResult:
        return ThreatIntelResult(
            provider=self.name,
            status=ProviderStatus.UNKNOWN,
            detail="no provider configured",
        )
