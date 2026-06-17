"""Tests for the real-time dashboard (REST snapshot + WebSocket stream)."""
from starlette.testclient import TestClient

from app.web import app

client = TestClient(app)


def test_health():
    with client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


def test_metrics_snapshot_has_keys():
    with client:
        r = client.get("/api/metrics")
        assert r.status_code == 200
        data = r.json()
        for key in ("requests_per_sec", "active_users", "total_sales",
                    "error_rate_pct", "uptime_pct", "timestamp"):
            assert key in data


def test_dashboard_page():
    with client:
        r = client.get("/")
        assert r.status_code == 200
        assert "Real-time Live Dashboard" in r.text


def test_websocket_streams_metrics():
    with client:
        with client.websocket_connect("/ws") as ws:
            data = ws.receive_json()
            assert "requests_per_sec" in data
            assert "timestamp" in data
