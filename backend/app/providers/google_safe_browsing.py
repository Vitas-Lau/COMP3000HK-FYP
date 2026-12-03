"""Google Safe Browsing adapter (scheduled for Sprint 2).

Security and privacy notes
--------------------------
* The API key is read from the environment (``SAFE_BROWSING_API_KEY``) and is
  never committed, logged, or returned to the browser.
* The URL is sent in an HTTPS POST body, not a query string, so it does not
  appear in proxy logs or browser history on the server side.
* No user identifier, IP address, referrer or email is attached to the call.
* On timeout, quota exhaustion or malformed response the adapter returns
  ``UNAVAILABLE`` - never ``CLEAN`` - so an outage cannot falsely reassure a
  user.
* The application never fetches the target page itself; only the vendor lookup
  is performed, which avoids SSRF.

Sprint 0 status: interface and mapping only; the network call is not written.
"""

from __future__ import annotations

import os

from backend.app.providers.base import (
    ProviderStatus,
    ThreatIntelProvider,
    ThreatIntelResult,
)


class SafeBrowsingProvider(ThreatIntelProvider):
    """Adapter from Safe Browsing v4 ``threatMatches`` to ``ThreatIntelResult``."""

    name = "safe_browsing"

    def __init__(self, api_key: str | None = None, timeout_seconds: float = 3.0) -> None:
        self._api_key = api_key or os.environ.get("SAFE_BROWSING_API_KEY", "")
        self._timeout_seconds = timeout_seconds

    def lookup(self, url: str) -> ThreatIntelResult:
        raise NotImplementedError(
            "Sprint 2: implement the v4 threatMatches lookup and map "
            "matches -> MALICIOUS, empty matches -> CLEAN, errors -> UNAVAILABLE."
        )
