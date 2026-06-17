"""FastAPI app: real-time WebSocket dashboard + REST snapshot."""
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .config import settings
from .state import broadcaster, snapshot

TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

_broadcaster_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _broadcaster_task
    _broadcaster_task = asyncio.create_task(broadcaster())
    yield
    _broadcaster_task.cancel()


app = FastAPI(title="Real-time Live Dashboard", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/metrics")
async def metrics():
    """Latest metrics snapshot (REST)."""
    return snapshot()


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html", {})


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    """Stream metrics to a connected browser every broadcast interval."""
    await websocket.accept()
    try:
        # Send an immediate snapshot so the client isn't blank for a second.
        await websocket.send_json(snapshot())
        while True:
            await asyncio.sleep(settings.broadcast_interval)
            await websocket.send_json(snapshot())
    except WebSocketDisconnect:
        pass
