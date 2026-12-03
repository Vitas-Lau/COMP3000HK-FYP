"""Analyzer package: pure URL inspection.

Analyzers must be deterministic and offline: given a URL string, they return
features and reasons without touching the network or the filesystem. This keeps
them fast, unit-testable and safe (no SSRF).
"""
