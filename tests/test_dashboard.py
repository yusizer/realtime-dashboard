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


def test_websocket_sends_immediate_snapshot():
    """The first WS frame must arrive without waiting for the interval."""
    with client:
        with client.websocket_connect("/ws") as ws:
            data = ws.receive_json()
            assert "active_users" in data
            assert "total_sales" in data


def test_metrics_snapshot_is_a_copy():
    """snapshot() returns a fresh dict — mutating it must not touch live state."""
    from app.state import METRICS, snapshot

    before = METRICS["total_sales"]
    snap = snapshot()
    snap["total_sales"] = -999
    assert METRICS["total_sales"] == before  # live state untouched


def test_metrics_values_in_expected_ranges():
    with client:
        data = client.get("/api/metrics").json()
        assert 0 <= data["error_rate_pct"] <= 100
        assert 0 <= data["uptime_pct"] <= 100
        assert data["requests_per_sec"] >= 0
        assert data["active_users"] >= 0
        assert data["total_sales"] >= 0


def test_metrics_timestamp_is_iso_with_utc_offset():
    with client:
        data = client.get("/api/metrics").json()
        ts = data["timestamp"]
        assert isinstance(ts, str)
        assert "T" in ts  # ISO 8601 date/time separator
        assert "+" in ts  # UTC offset present (timezone-aware)


def test_metrics_endpoint_is_json():
    with client:
        r = client.get("/api/metrics")
        assert r.headers["content-type"].startswith("application/json")


def test_dashboard_page_references_websocket():
    with client:
        html = client.get("/").text
        assert "/ws" in html  # the page wires up the WebSocket client


def test_unknown_route_returns_404():
    with client:
        assert client.get("/does-not-exist").status_code == 404


def test_tick_advances_state():
    """_tick() must update metrics in place (timestamp + rps move forward)."""
    from app.state import METRICS, _tick

    ts_before = METRICS["timestamp"]
    _tick()
    assert METRICS["timestamp"] != ts_before
    assert METRICS["requests_per_sec"] >= 120


def test_broadcaster_does_not_decrease_sales():
    """Running the broadcaster briefly must not reduce total_sales."""
    import asyncio

    from app import state

    sales_before = state.METRICS["total_sales"]

    async def run():
        task = asyncio.create_task(state.broadcaster())
        await asyncio.sleep(0.05)  # let at least one tick happen
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(run())
    assert state.METRICS["total_sales"] >= sales_before
