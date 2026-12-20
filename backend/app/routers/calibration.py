"""Calibration endpoints - virtual calibration records only.

Never claims certified physical calibration; produces offset estimates
between a reference value and the simulated sensor reading.
"""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..aqi import compute_aqi
from ..database import get_db
from ..models import Calibration, Device, Reading

router = APIRouter(prefix="/api/calibration", tags=["calibration"])


class CalibrationRequest(BaseModel):
    device_code: str
    sensor: str                       # MQ135 | PMS5003 | DHT22
    reference_value: float
    simulated_value: float | None = None
    notes: str | None = None


@router.post("")
async def create_calibration(req: CalibrationRequest,
                             db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Device).where(Device.device_id == req.device_code))
    device = res.scalar_one_or_none()
    if not device:
        raise HTTPException(404, "device not found")

    # Use latest reading for simulated value if not provided
    simulated = req.simulated_value
    before_aqi = after_aqi = None
    if simulated is None:
        lr = await db.execute(
            select(Reading).where(Reading.device_id == device.id)
            .order_by(Reading.timestamp.desc()).limit(1))
        last = lr.scalar_one_or_none()
        if last:
            if req.sensor == "PMS5003":
                simulated = last.pm2_5
            elif req.sensor == "MQ135":
                simulated = last.gas_proxy
            elif req.sensor == "DHT22":
                simulated = last.temperature_c
            before_aqi = last.aqi

    offset = round(req.reference_value - (simulated or 0.0), 4)

    cal = Calibration(
        device_id=device.id, device_code=req.device_code, sensor=req.sensor,
        reference_value=req.reference_value, simulated_value=simulated,
        offset=offset, before_aqi=before_aqi, after_aqi=after_aqi,
        notes=req.notes or "Virtual calibration - not a certified physical calibration",
        created_at=time.time(),
    )
    db.add(cal)
    await db.commit()
    return {"ok": True, "calibration": _cal_dict(cal),
            "disclaimer": "Virtual calibration estimate only"}


@router.get("")
async def list_calibrations(db: AsyncSession = Depends(get_db),
                            device_code: str | None = None,
                            limit: int = 100):
    q = select(Calibration).order_by(Calibration.created_at.desc()).limit(limit)
    if device_code:
        q = q.where(Calibration.device_code == device_code)
    res = await db.execute(q)
    rows = res.scalars().all()
    return {"calibrations": [_cal_dict(c) for c in rows],
            "count": len(rows), "simulation": True}


def _cal_dict(c: Calibration) -> dict:
    return {
        "id": c.id, "device_code": c.device_code, "sensor": c.sensor,
        "reference_value": c.reference_value, "simulated_value": c.simulated_value,
        "offset": c.offset, "before_aqi": c.before_aqi, "after_aqi": c.after_aqi,
        "notes": c.notes, "created_at": c.created_at, "simulation": True,
    }
