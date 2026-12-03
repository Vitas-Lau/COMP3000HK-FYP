"""Sprint 0 smoke tests.

These tests exercise the only two behaviours that exist at this stage:
the health endpoint and the static frontend mount. They are intentionally
fast and offline.
"""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "phishing-self-check"
    assert payload["version"] == "0.1.0"
    assert payload["environment"] == "development"


def test_health_does_not_echo_request_data() -> None:
    """A query string must not be reflected in the health payload (no PII echo)."""
    response = client.get("/api/health", params={"email": "someone@example.com"})

    assert response.status_code == 200
    assert "someone@example.com" not in response.text


def test_frontend_index_is_served() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "釣魚自檢" in response.text
