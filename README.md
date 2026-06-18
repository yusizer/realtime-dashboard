# Real-time Live Dashboard ⚡

![CI](https://github.com/yusizer/realtime-dashboard/actions/workflows/ci.yml/badge.svg)
**Live demo:** https://realtime-dashboard-j3ny.onrender.com/

A FastAPI dashboard that streams live metrics to every connected browser over
**WebSockets** — numbers update in real time and a sparkline draws itself as
data arrives. A REST snapshot endpoint is included for non-real-time consumers.

> **Live demo:** _<добавь Railway-домен>_ ·
> **Source:** https://github.com/yusizer/realtime-dashboard

## Features

- **WebSocket streaming**: a background broadcaster updates metrics every second
  and pushes them to all connected clients — open the dashboard in two tabs and
  watch them tick together.
- **Live UI**: metric cards + an auto-drawing canvas sparkline for requests/sec.
- **REST snapshot**: `GET /api/metrics` returns the latest values (for scripts,
  alerts, or embedding).
- **Auto-reconnect**: the client reconnects if the socket drops.
- **Lifespan-managed** background task (proper startup/shutdown, no leaks).
- **Tests**: REST snapshot, dashboard page, and a WebSocket stream test.

## Stack

| Layer    | Technology                         |
|----------|------------------------------------|
| API      | FastAPI + WebSockets               |
| Server   | uvicorn (ASGI)                     |
| UI       | Jinja2 + vanilla JS + canvas       |
| Tests    | pytest + Starlette TestClient (WS) |
| Deploy   | Docker → Railway                   |

## Structure

```
realtime-dashboard/
├── app/
│   ├── __main__.py     # entrypoint (uvicorn)
│   ├── config.py       # settings (.env: BROADCAST_INTERVAL, …)
│   ├── state.py        # in-memory metrics + background broadcaster
│   ├── web.py          # FastAPI: /ws, /api/metrics, /, /health
│   └── templates/dashboard.html
├── tests/test_dashboard.py
├── requirements.txt
└── Dockerfile
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # Windows: copy .env.example .env
python -m app
```

Open http://localhost:8000 — the numbers update every second. Open it in a
second tab to see both stay in sync.

- REST snapshot: http://localhost:8000/api/metrics
- Health:        http://localhost:8000/health

## Run tests

```bash
pip install -r requirements.txt
pytest -v
```

## Deploy to Railway

1. Push the repo to GitHub.
2. https://railway.app → **New Project → Deploy from GitHub repo** → select this repo.
3. Railway auto-detects the `Dockerfile`.
4. **Variables** (optional): `BROADCAST_INTERVAL`.
5. Railway sets `PORT` automatically (the WebSocket URL adapts to wss://).
6. Open the public domain → the live dashboard is your demo.

## API reference

| Method | Path           | Description                              |
|--------|----------------|------------------------------------------|
| GET    | /              | Live dashboard (WebSocket client)        |
| WS     | /ws            | Stream metrics JSON every interval       |
| GET    | /api/metrics   | Latest metrics snapshot (REST)           |
| GET    | /health        | Health check                             |

### Wire real data

The broadcaster in `app/state.py` currently simulates metrics. To wire real
data, replace `_tick()` with reads from your source (a database query, Redis
counters, another API) — the WebSocket plumbing stays the same.

## Screenshots

| Dashboard | Two tabs in sync |
|:---:|:---:|
| ![dashboard](docs/dashboard.png) | ![sync](docs/sync.png) |

_Drop screenshots in `docs/` after running._
