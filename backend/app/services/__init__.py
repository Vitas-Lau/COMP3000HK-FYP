"""Service package: use-case orchestration.

Services depend on abstract collaborators (``UrlAnalyzer``,
``ThreatIntelProvider``) supplied through their constructors. This is the
Dependency Inversion Principle in practice: the use case does not import a
concrete API client, so providers can be swapped or faked in tests.
"""
