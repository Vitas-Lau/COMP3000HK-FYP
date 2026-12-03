"""Use case: check one URL and explain the verdict (RQ2).

The service orchestrates collaborators but owns no detection logic itself:

* ``UrlAnalyzer`` supplies offline lexical evidence.
* ``ThreatIntelProvider`` adapters supply external reputation evidence.

Both are injected, so the service can be tested with fakes and extended with
new providers without modification (Open/Closed + Dependency Inversion).

Sprint 0 status: the pipeline is wired, but the lexical analyzer is a stub, so
every response is ``unknown``. Score fusion, thresholds and disagreement
handling are Sprint 2 work and must be evaluated against the protocol in
``evaluation/README.md`` before being exposed publicly.
"""

from __future__ import annotations

from collections.abc import Sequence

from backend.app.analyzers.base import UrlAnalyzer
from backend.app.providers.base import ThreatIntelProvider
from backend.app.schemas.url_check import (
    ProviderSummary,
    Reason as ReasonSchema,
    RiskLevel,
    UrlCheckResponse,
)


class UrlCheckService:
    """Coordinates analyzers and providers for a single URL check."""

    def __init__(
        self,
        analyzer: UrlAnalyzer,
        providers: Sequence[ThreatIntelProvider] = (),
    ) -> None:
        self._analyzer = analyzer
        self._providers = tuple(providers)

    def check(self, url: str) -> UrlCheckResponse:
        """Return an explainable verdict for ``url``.

        The submitted URL is used in memory only and is never logged or
        persisted by this method.
        """
        analysis = self._analyzer.analyze(url)
        intel = [provider.lookup(url) for provider in self._providers]

        provider_summary = [
            ProviderSummary(provider=result.provider, status=result.status.value)
            for result in intel
        ]

        if not analysis.complete:
            return UrlCheckResponse(
                risk_level=RiskLevel.UNKNOWN,
                score=0,
                reasons=[
                    ReasonSchema(code=r.code, message_key=r.message_key, weight=r.weight)
                    for r in analysis.reasons
                ],
                provider_summary=provider_summary,
            )

        # Sprint 2 will fuse lexical score and provider verdicts here.
        return UrlCheckResponse(
            risk_level=self._risk_from_score(analysis.score),
            score=analysis.score,
            reasons=[
                ReasonSchema(code=r.code, message_key=r.message_key, weight=r.weight)
                for r in analysis.reasons
            ],
            provider_summary=provider_summary,
        )

    @staticmethod
    def _risk_from_score(score: int) -> RiskLevel:
        """Map a 0-100 suspicion score to a coarse band.

        Thresholds are provisional and will be calibrated on the evaluation
        dataset; they are kept in one place so calibration does not touch the
        scoring code.
        """
        if score >= 70:
            return RiskLevel.HIGH
        if score >= 40:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
