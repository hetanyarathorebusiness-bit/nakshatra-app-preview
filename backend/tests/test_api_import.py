from app.main import app

def test_backend_exposes_expected_routes():
    paths = {route.path for route in app.routes}
    assert "/health" in paths
    assert "/api/chart/from-place" in paths
    assert "/api/rishi" in paths
    assert "/api/reports/kundli.pdf" in paths
