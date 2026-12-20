"""Device management endpoints."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import Device, Reading
from ..alerts import OFFLINE_TIMEOUT_S

router = APIRouter(prefix="/api/devices", tags=["devices"])


@router.get("")
async def list_devices(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Device).order_by(Device.device_id))
    devices = res.scalars().all()
    now = time.time()
    out = []
    for d in devices:
        online = d.online and (now - (d.last_seen or 0)) < OFFLINE_TIMEOUT_S
        # latest reading for quick stats
        lr = await db.execute(
            select(Reading).where(Reading.device_id == d.id)
            .order_by(Reading.timestamp.desc()).limit(1))
        last = lr.scalar_one_or_none()
        out.append({
            "id": d.id, "device_id": d.device_id, "name": d.name,
            "zone": d.zone, "latitude": d.latitude, "longitude": d.longitude,
            "description": d.description, "online": online,
            "last_seen": d.last_seen, "firmware_version": d.firmware_version,
            "led_state": d.led_state, "buzzer": d.buzzer,
            "scenario": d.scenario,
            "last_reading": {
                "pm2_5": last.pm2_5, "pm10": last.pm10,
                "temperature_c": last.temperature_c,
                "aqi": last.aqi, "aqi_category": last.aqi_category,
                "timestamp": last.timestamp,
            } if last else None,
        })
    return {"devices": out, "count": len(out), "simulation": True}


@router.get("/{device_code}")
async def get_device(device_code: str, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Device).where(Device.device_id == device_code))
    d = res.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "device not found")
    lr = await db.execute(
        select(Reading).where(Reading.device_id == d.id)
        .order_by(Reading.timestamp.desc()).limit(1))
    last = lr.scalar_one_or_none()
    now = time.time()
    return {
        "id": d.id, "device_id": d.device_id, "name": d.name, "zone": d.zone,
        "latitude": d.latitude, "longitude": d.longitude,
        "description": d.description,
        "online": d.online and (now - (d.last_seen or 0)) < OFFLINE_TIMEOUT_S,
        "last_seen": d.last_seen, "firmware_version": d.firmware_version,
        "led_state": d.led_state, "buzzer": d.buzzer, "scenario": d.scenario,
        "last_reading": last.raw_json if last else None,
    }


@router.post("/{device_code}/command")
async def send_command(device_code: str, command: str,
                       db: AsyncSession = Depends(get_db)):
    """Publish a command to the device's MQTT commands topic."""
    res = await db.execute(select(Device).where(Device.device_id == device_code))
    if not res.scalar_one_or_none():
        raise HTTPException(404, "device not found")
    try:
        import paho.mqtt.client as mqtt
        import os, json
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                             client_id=f"cmd-{device_code}")
        client.connect(os.getenv("MQTT_HOST", "localhost"),
                       int(os.getenv("MQTT_PORT", "1883")), keepalive=10)
        topic = f"airquality/{device_code}/commands"
        client.publish(topic, json.dumps({"command": command,
                                          "simulation": True}), qos=1)
        client.disconnect()
        return {"ok": True, "device_id": device_code, "command": command,
                "topic": topic}
    except Exception as exc:
        raise HTTPException(502, f"MQTT command failed: {exc}")
