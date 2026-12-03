"""Provider package: adapters for external threat-intelligence services.

Each provider translates one vendor's JSON into the domain-level
``ThreatIntelResult``. The rest of the application never sees vendor-specific
fields, which is the Adapter Pattern and keeps the domain stable when a vendor
changes or a free tier disappears.
"""
