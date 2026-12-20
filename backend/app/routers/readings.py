"""Readings endpoints: latest, history, CSV export."""
from __future__ import annotations

import csv
import io
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..analytics import recent_readings, _reading_dict
from ..database import get_db
from ..models import Reading

router = APIRouter(prefix="/api/readings", tags=["readings"])


@router.get("/latest")
async def latest(db: AsyncSession = Depends(get_db),
                 device_code: str | None = None,
                 limit: int = Query(50, le=500)):
    rows = await recent_readings(db, limit=limit, device_code=device_code)
    return {"readings": rows, "count": len(rows), "simulation": True}


@router.get("/{device_code}/history")
async def history(device_code: str, db: AsyncSession = Depends(get_db),
                  hours: float = Query(24, gt=0, le=24 * 90),
                  limit: int = Query(500, le=5000)):
    cutoff = __import__("time").time() - hours * 3600
    res = await db.execute(
        select(Reading).where(Reading.device_code == device_code,
                              Reading.timestamp >= cutoff)
        .order_by(Reading.timestamp).limit(limit))
    rows = [_reading_dict(r) for r in res.scalars().all()]
    return {"device_id": device_code, "hours": hours,
            "readings": rows, "count": len(rows), "simulation": True}


@router.get("/export.csv")
async def export_csv(db: AsyncSession = Depends(get_db),
                     device_code: str | None = None,
                     hours: float = Query(24, gt=0, le=24 * 365)):
    cutoff = __import__("time").time() - hours * 3600
    q = select(Reading).where(Reading.timestamp >= cutoff).order_by(Reading.timestamp)
    if device_code:
        q = q.where(Reading.device_code == device_code)
    res = await db.execute(q)
    rows = res.scalars().all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["timestamp", "iso", "device", "pm1_0", "pm2_5", "pm10",
                     "temp_c", "humidity_pct", "gas_proxy", "co_ppm",
                     "co2_ppm", "aqi", "aqi_category", "simulation"])
    for r in rows:
        writer.writerow([r.timestamp, r.iso_timestamp, r.device_code,
                         r.pm1_0, r.pm2_5, r.pm10, r.temperature_c,
                         r.humidity_pct, r.gas_proxy, r.co_ppm, r.co2_ppm,
                         r.aqi, r.aqi_category, r.simulation])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=readings.csv"})
