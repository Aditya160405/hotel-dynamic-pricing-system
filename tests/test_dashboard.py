from pathlib import Path

from fastapi.testclient import TestClient

from revenue_engine.api import app


def test_dashboard_asset_files_exist():
    root = Path("frontend")

    assert (root / "index.html").exists()
    assert (root / "assets" / "styles.css").exists()
    assert (root / "assets" / "app.js").exists()


def test_dashboard_route_serves_html():
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Hotel Occupancy Prediction" in response.text

