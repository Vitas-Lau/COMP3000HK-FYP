"""Domain contracts for URL analyzers (Strategy Pattern).

An analyzer is a pure function object: it receives a URL string and returns a
score plus reasons. It must not perform network or filesystem I/O, which keeps
it deterministic, fast and safe from SSRF.

The interface belongs to the domain; concrete analyzers depend on it, not the
other way round (Dependency Inversion Principle). New detection strategies can
be added without editing the service that consumes them (Open/Closed).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class Reason:
    """A single explanation emitted by an analyzer.

    ``message_key`` is resolved by the frontend i18n dictionary so that every
    reason exists in both Traditional Chinese and English.
    """

    code: str
    message_key: str
    weight: float = 0.0


@dataclass(frozen=True, slots=True)
class AnalyzerResult:
    """Output of one analyzer.

    ``complete`` is False while an analyzer is still a Sprint 0 stub. The
    service then reports ``unknown`` rather than implying the URL is safe.
    """

    score: int
    reasons: tuple[Reason, ...] = ()
    complete: bool = True


class UrlAnalyzer(ABC):
    """Port implemented by every URL analysis strategy."""

    name: ClassVar[str]

    @abstractmethod
    def analyze(self, url: str) -> AnalyzerResult:
        """Return a 0-100 suspicion score and the reasons behind it."""
        raise NotImplementedError
