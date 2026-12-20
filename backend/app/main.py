"""FastAPI application entrypoint for the Air Quality Monitoring System."""
from __future__ import annotations

import asyncio
import logging
import os
import sys
import time

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

# Ensure repo root is importable (for `simulation` package used by circuit API)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from .config import get_settings
from .database import AsyncSessionLocal, Base, engine, get_db
from .models import Device
from .routers import (alerts, analytics, aqi, calibration, citizen, circuit,
                      devices, readings)
from .ws_hub import hub

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("app.main")

settings = get_settings()

broker = None
subscriber = None


async def _offline_sweeper() -> None:
    """Mark devices offline if no heartbeat/data within timeout."""
    from .alerts import OFFLINE_TIMEOUT_S
    while True:
        await asyncio.sleep(15)
        try:
            async with AsyncSessionLocal() as session:
                cutoff = time.time() - OFFLINE_TIMEOUT_S
                res = await session.execute(
                    select(Device).where(Device.online == True,  # noqa: E712
                                         Device.last_seen < cutoff))
                stale = res.scalars().all()
                for d in stale:
                    d.online = False
                    logger.info("Device %s marked offline", d.device_id)
                    await hub.broadcast({"type": "status",
                                         "device_id": d.device_id,
                                         "online": False,
                                         "simulation": True})
                if stale:
                    await session.commit()
        except Exception:
            logger.exception("offline sweeper error")


async def _seed_devices() -> None:
    """Pre-register the five virtual nodes so dashboards show them immediately."""
    try:
        from simulation.nodes import NODES
    except Exception:
        NODES = []
    async with AsyncSessionLocal() as session:
        for n in NODES:
            res = await session.execute(
                select(Device).where(Device.device_id == n["device_id"]))
            if res.scalar_one_or_none() is None:
                session.add(Device(device_id=n["device_id"], name=n["name"],
                                   zone=n["zone"], latitude=n["latitude"],
                                   longitude=n["longitude"],
                                   description=n["description"],
                                   online=False))
        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global broker, subscriber
    # Create tables (SQLite dev). For Postgres use Alembic migrations.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _seed_devices()

    # Embedded MQTT broker when requested (no Docker needed)
    if settings.embedded_mqtt_broker:
        try:
            from .mqtt_broker import EmbeddedBroker
            broker = EmbeddedBroker(port=settings.mqtt_port)
            await broker.start()
            await asyncio.sleep(0.5)
        except Exception:
            logger.exception("Embedded broker failed to start")

    # MQTT subscriber -> ingestion pipeline
    try:
        from .mqtt_subscriber import MQTTSubscriber
        subscriber = MQTTSubscriber(AsyncSessionLocal,
                                    host=settings.mqtt_host,
                                    port=settings.mqtt_port)
        await subscriber.start()
    except Exception:
        logger.exception("MQTT subscriber failed to start")

    sweeper = asyncio.create_task(_offline_sweeper())
    logger.info("Backend started on %s:%s", settings.backend_host,
                settings.backend_port)
    yield
    sweeper.cancel()
    if subscriber:
        await subscriber.stop()
    if broker:
        await broker.stop()
    await engine.dispose()


app = FastAPI(
    title="AI-Enabled IoT Smart City Air Quality Monitoring System",
    description="Virtual ESP32 simulation prototype. All readings are "
                "simulated - no physical measurements are taken.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (devices, readings, alerts, aqi, analytics, calibration,
          citizen, circuit):
    app.include_router(r.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "simulation": True, "time": time.time()}


@app.post("/api/ingest")
async def ingest(payload: dict, db: AsyncSession = Depends(get_db)):
    """Manual ingestion endpoint (testing/demo). Same pipeline as MQTT."""
    from .ingestion import ingest_data, ingest_status
    mtype = payload.get("type")
    if mtype == "data":
        r = await ingest_data(db, payload)
        return {"ok": r is not None, "reading_id": r.id if r else None}
    if mtype in ("status", "heartbeat"):
        await ingest_status(db, payload)
        return {"ok": True}
    return {"ok": False, "error": "unsupported type"}


@app.get("/api/system/info")
async def system_info():
    return {
        "name": "Smart City Air Quality & Pollution Monitoring System",
        "version": "1.0.0",
        "mode": "simulation prototype",
        "simulation": True,
        "certified": False,
        "components": {
            "nodes": 5,
            "mqtt": {"host": settings.mqtt_host, "port": settings.mqtt_port,
                     "embedded_broker": settings.embedded_mqtt_broker},
            "database": settings.database_url.split("://", 1)[0],
            "aqi_methodology": "CPCB (Simulated AQI Estimate)",
        },
    }


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await hub.connect(ws)
    try:
        while True:
            # keep connection alive; clients may send pings
            await ws.receive_text()
    except WebSocketDisconnect:
        await hub.disconnect(ws)
    except Exception:
        await hub.disconnect(ws)


# Serve the built frontend (frontend/dist) on the same origin as the API.
FRONTEND_DIST = os.path.join(ROOT, "frontend", "dist")
if os.path.isdir(FRONTEND_DIST):
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles

    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")),
              name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        # SPA fallback: any non-API GET returns index.html
        if full_path.startswith("api/") or full_path == "api":
            from fastapi import HTTPException
            raise HTTPException(404, "not found")
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
