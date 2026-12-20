"""Citizen-facing dashboard summary endpoint."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..alerts import OFFLINE_TIMEOUT_S
from ..database import get_db
from ..models import Alert, Device, Reading

router = APIRouter(prefix="/api/citizen", tags=["citizen"])

ADVICE = {
    "Good": "Air quality is satisfactory. Normal outdoor activities are fine.",
    "Satisfactory": "Air quality is acceptable. Sensitive individuals may notice minor effects.",
    "Moderately Polluted": "Avoid prolonged outdoor exertion if you are sensitive to air pollution.",
    "Poor": "Avoid prolonged outdoor exertion; consider masks for sensitive groups.",
    "Very Poor": "Avoid outdoor physical activity; keep windows closed where possible.",
    "Severe": "Stay indoors; limit all outdoor exposure until conditions improve.",
    "No Data": "No recent data available for this zone.",
}


@router.get("/summary")
async def citizen_summary(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Device).order_by(Device.device_id))
    devices = res.scalars().all()
    now = time.time()

    zones = []
    aqi_values = []
    for d in devices:
        lr = await db.execute(
            select(Reading).where(Reading.device_id == d.id)
            .order_by(Reading.timestamp.desc()).limit(1))
        last = lr.scalar_one_or_none()
        online = d.online and (now - (d.last_seen or 0)) < OFFLINE_TIMEOUT_S
        cat = last.aqi_category if last else "No Data"
        if last and last.aqi is not None:
            aqi_values.append(last.aqi)
        zones.append({
            "device_id": d.device_id, "name": d.name, "zone": d.zone,
            "online": online,
            "aqi": last.aqi if last else None,
            "category": cat,
            "advice": ADVICE.get(cat, ADVICE["No Data"]),
            "pm2_5": last.pm2_5 if last else None,
            "pm10": last.pm10 if last else None,
            "aqi_label": last.aqi_label if last else None,
            "simulation": True,
        })

    city_aqi = round(sum(aqi_values) / len(aqi_values), 1) if aqi_values else None
    worst = max(zones, key=lambda z: z["aqi"] or -1) if zones else None

    active_alerts = await db.execute(
        select(func.count(Alert.id)).where(Alert.status == "active"))

    return {
        "city_aqi_estimate": city_aqi,
        "city_category": (zones and worst["category"]) or "No Data",
        "label": "Simulated AQI Estimate",
        "zones": zones,
        "worst_zone": worst["device_id"] if worst else None,
        "active_alerts": active_alerts.scalar() or 0,
        "advice": ADVICE.get(worst["category"] if worst else "No Data",
                             ADVICE["No Data"]),
        "simulation": True,
        "certified": False,
        "generated_at": now,
    }
