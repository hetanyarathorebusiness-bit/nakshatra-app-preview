from app.main import app

def test_backend_exposes_expected_routes():
    paths = {route.path for route in app.routes}
    assert "/health" in paths
    assert "/api/chart/from-place" in paths
    assert "/api/rishi" in paths
    assert "/api/reports/kundli.pdf" in paths


def test_api_rate_limit_returns_429_after_configured_threshold(monkeypatch):
    from fastapi.testclient import TestClient
    from app import main

    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-signing-secret-" + "x" * 48)
    monkeypatch.setattr(main, "RATE_LIMITS", {"/api/chart": (1, 60)})
    main._rate_events.clear()
    payload = {
        "name": "Rate Limit Test",
        "birth_date": "2000-01-01",
        "birth_time": "12:00:00",
        "place": "Jaipur",
        "latitude": 26.9124,
        "longitude": 75.7873,
        "timezone": "Asia/Kolkata",
    }
    with TestClient(main.app) as client:
        first = client.post("/api/chart", json=payload)
        second = client.post("/api/chart", json=payload)
    assert first.status_code == 200
    assert second.status_code == 429
    assert second.headers["retry-after"]
