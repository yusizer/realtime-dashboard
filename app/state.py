"""Live metrics state + background broadcaster task."""
import asyncio
import random
import time
from datetime import datetime, timezone

from .config import settings

# In-memory metrics, updated by the broadcaster and read by clients.
METRICS: dict = {
    "requests_per_sec": 0,
    "active_users": 0,
    "total_sales": 0,
    "error_rate_pct": 0.0,
    "uptime_pct": 100.0,
    "timestamp": datetime.now(timezone.utc).isoformat(),
}

_broadcasters: int = 0


def snapshot() -> dict:
    return dict(METRICS)


def _tick() -> None:
    """Advance the simulated metrics by one step."""
    METRICS["requests_per_sec"] = random.randint(120, 900)
    METRICS["active_users"] = max(0, METRICS["active_users"] + random.randint(-8, 12))
    METRICS["total_sales"] += random.randint(0, 5)
    METRICS["error_rate_pct"] = round(random.uniform(0.1, 2.5), 2)
    METRICS["uptime_pct"] = round(100 - METRICS["error_rate_pct"] / 25, 2)
    METRICS["timestamp"] = datetime.now(timezone.utc).isoformat()


async def broadcaster() -> None:
    """Update metrics forever at the configured interval."""
    global _broadcasters
    _broadcasters += 1
    try:
        while True:
            _tick()
            await asyncio.sleep(settings.broadcast_interval)
    except asyncio.CancelledError:
        pass
    finally:
        _broadcasters -= 1
