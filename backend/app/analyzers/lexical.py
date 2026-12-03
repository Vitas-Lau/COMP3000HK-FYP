"""Lexical/domain analyzer (scheduled for Sprint 1-2).

Design intent
-------------
Phishing URLs leak signals in their surface form: excessive length, many
subdomains, digits or hyphens in the host, punycode mixed-script labels,
IP-literal hosts, suspicious top-level domains and small edit distances to
brand names. These features are cheap, privacy-preserving (the URL never
leaves the server) and explainable, which matters more for a learning tool
than a marginal accuracy gain from an opaque model.

Sprint 0 status: stub only. It returns a neutral result with ``complete=False``
so the service reports ``unknown``. No scoring rules are implemented yet.
"""

from __future__ import annotations

from backend.app.analyzers.base import AnalyzerResult, Reason, UrlAnalyzer


class LexicalUrlAnalyzer(UrlAnalyzer):
    """Deterministic, offline URL feature scorer.

    Sprint 1 implementation checklist (kept deliberately out of Sprint 0):

    * parse with ``urllib.parse`` and normalise case / trailing dot;
    * length, host length, label count, digit ratio, hyphen count;
    * IP-literal host and punycode / mixed-script detection;
    * brand-token similarity against a small, locally stored allowlist;
    * return one ``Reason`` per triggered rule with a stable ``message_key``.

    No DNS resolution, WHOIS lookup or page fetch is permitted here.
    """

    name = "lexical"

    def analyze(self, url: str) -> AnalyzerResult:
        return AnalyzerResult(
            score=0,
            reasons=(Reason(code="not_scored", message_key="reason.not_scored"),),
            complete=False,
        )
