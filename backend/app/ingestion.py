"""Ingestion pipeline: validate MQTT payload -> persist reading -> update
device -> evaluate alerts -> broadcast over WebSocket."""
from __future__ import annotations

import json
import logging
import time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import alerts as alert_engine
from .aqi import compute_aqi
from .models import Alert, Device, Reading
from .ws_hub import hub

logger = logging.getLogger("app.ingestion")

REQUIRED_FIELDS = ("device_id", "type", "simulation", "timestamp")


def validate_payload(payload: dict) -> tuple[bool, str]:
    if not isinstance(payload, dict):
        return False, "payload is not a JSON object"
    for f in REQUIRED_FIELDS:
        if f not in payload:
            return False, f"missing required field '{f}'"
    if payload.get("simulation") is not True:
        return False, "payload is not marked as simulation"
    if payload.get("type") not in ("data", "status", "heartbeat", "alerts", "commands"):
        return False, f"unknown message type '{payload.get('type')}'"
    return True, "ok"


async def upsert_device(session: AsyncSession, payload: dict) -> Device:
    code = payload["device_id"]
    res = await session.execute(select(Device).where(Device.device_id == code))
    device = res.scalar_one_or_none()
    if device is None:
        device = Device(device_id=code, name=payload.get("name", code),
                        zone=payload.get("zone"),
                        latitude=payload.get("latitude"),
                        longitude=payload.get("longitude"),
                        description=payload.get("description"))
        session.add(device)
        await session.flush()
    device.name = payload.get("name", device.name)
    device.zone = payload.get("zone", device.zone)
    device.latitude = payload.get("latitude", device.latitude)
    device.longitude = payload.get("longitude", device.longitude)
    device.online = bool(payload.get("online", True))
    device.last_seen = time.time()
    if payload.get("scenario"):
        device.scenario = payload["scenario"]
    fw = payload.get("firmware")
    if isinstance(fw, dict):
        if fw.get("firmware"):
            device.firmware_version = fw["firmware"]
        if fw.get("led_state"):
            device.led_state = json.dumps(fw["led_state"])
        if "buzzer" in fw:
            device.buzzer = bool(fw["buzzer"])
    elif isinstance(fw, str) and fw:
        device.firmware_version = fw
    # heartbeat payloads carry led_state/buzzer at top level
    if isinstance(payload.get("led_state"), dict):
        device.led_state = json.dumps(payload["led_state"])
    if "buzzer" in payload:
        device.buzzer = bool(payload["buzzer"])
    return device


def _extract_flat(payload: dict) -> dict:
    """Extract flat metric fields from a nested data payload."""
    mq = payload.get("mq135") or {}
    pm = payload.get("pms5003") or {}
    th = payload.get("dht22") or {}
    co = payload.get("co") or {}
    co2 = payload.get("co2") or {}

    def val(d, k):
        return d.get(k) if isinstance(d, dict) and d.get("available", True) else None

    return {
        "pm1_0": val(pm, "pm1_0"),
        "pm2_5": val(pm, "pm2_5"),
        "pm10": val(pm, "pm10"),
        "temperature_c": val(th, "temperature_c"),
        "humidity_pct": val(th, "humidity_pct"),
        "gas_proxy": val(mq, "gas_proxy"),
        "aqi_proxy": val(mq, "aqi_proxy"),
        "co_ppm": val(co, "co_ppm"),
        "co2_ppm": val(co2, "co2_ppm"),
        "available": payload.get("available", True),
    }


async def ingest_data(session: AsyncSession, payload: dict) -> Reading | None:
    """Persist a 'data' message and run alert evaluation."""
    ok, reason = validate_payload(payload)
    if not ok:
        logger.warning("Rejected payload: %s", reason)
        return None
    if payload.get("type") != "data":
        return None

    device = await upsert_device(session, payload)
    flat = _extract_flat(payload)

    aqi_res = compute_aqi(pm25=flat["pm2_5"], pm10=flat["pm10"],
                          co_ppm=flat["co_ppm"])

    reading = Reading(
        device_id=device.id,
        device_code=device.device_id,
        timestamp=float(payload.get("timestamp", time.time())),
        iso_timestamp=payload.get("iso_timestamp"),
        simulation=True,
        available=bool(flat["available"]),
        pm1_0=flat["pm1_0"], pm2_5=flat["pm2_5"], pm10=flat["pm10"],
        temperature_c=flat["temperature_c"], humidity_pct=flat["humidity_pct"],
        gas_proxy=flat["gas_proxy"], aqi_proxy=flat["aqi_proxy"],
        co_ppm=flat["co_ppm"], co2_ppm=flat["co2_ppm"],
        aqi=aqi_res["aqi"],
        aqi_category=aqi_res["category"],
        aqi_label=aqi_res["label"],
        raw_json=json.dumps(payload)[:60000],
    )
    session.add(reading)
    await session.flush()

    await _evaluate_alerts(session, device, flat, reading.timestamp)

    await session.commit()

    # Broadcast live update
    await hub.broadcast({
        "type": "reading",
        "device_id": device.device_id,
        "name": device.name,
        "zone": device.zone,
        "latitude": device.latitude,
        "longitude": device.longitude,
        "pm2_5": flat["pm2_5"], "pm10": flat["pm10"], "pm1_0": flat["pm1_0"],
        "temperature_c": flat["temperature_c"], "humidity_pct": flat["humidity_pct"],
        "gas_proxy": flat["gas_proxy"], "co_ppm": flat["co_ppm"],
        "co2_ppm": flat["co2_ppm"],
        "aqi": aqi_res["aqi"], "aqi_category": aqi_res["category"],
        "aqi_label": aqi_res["label"],
        "simulation": True,
        "timestamp": reading.timestamp,
    })
    return reading


async def ingest_status(session: AsyncSession, payload: dict) -> None:
    ok, reason = validate_payload(payload)
    if not ok:
        logger.warning("Rejected status payload: %s", reason)
        return
    device = await upsert_device(session, payload)
    await session.commit()
    await hub.broadcast({
        "type": "status",
        "device_id": device.device_id,
        "online": device.online,
        "last_seen": device.last_seen,
        "led_state": device.led_state,
        "buzzer": device.buzzer,
        "simulation": True,
    })


async def _evaluate_alerts(session: AsyncSession, device: Device,
                           flat: dict, ts: float) -> None:
    """Create/update/resolve alerts for a device based on current metrics."""
    # Flat dict compatible with alert engine (it understands nested or flat)
    eval_dict = dict(flat)
    eval_dict["mq135"] = {"gas_proxy": flat.get("gas_proxy"), "available": True}
    eval_dict["dht22"] = {"temperature_c": flat.get("temperature_c"),
                          "available": True}

    events = alert_engine.evaluate_reading(device.device_id, eval_dict)
    now = time.time()

    for metric, spec_value in (
        ("pm2_5", flat.get("pm2_5")), ("pm10", flat.get("pm10")),
        ("co2_ppm", flat.get("co2_ppm")), ("co_ppm", flat.get("co_ppm")),
        ("gas_proxy", flat.get("gas_proxy")),
        ("temperature_c", flat.get("temperature_c")),
    ):
        metric_key = {"co2_ppm": "co2", "co_ppm": "co"}.get(metric, metric)
        active_res = await session.execute(
            select(Alert).where(
                Alert.device_id == device.id,
                Alert.metric == metric_key,
                Alert.status == "active",
            )
        )
        active = active_res.scalars().first()

        breached = metric_key in {e.metric for e in events}
        sev = alert_engine.severity_for(metric_key, spec_value)

        if breached and active is None:
            ev = next(e for e in events if e.metric == metric_key)
            alert = Alert(
                device_id=device.id, device_code=device.device_id,
                metric=metric_key, severity=ev.severity, value=ev.value,
                threshold=ev.threshold, message=ev.message,
                dedup_key=ev.dedup_key, status="active",
                created_at=now, last_seen=now,
            )
            session.add(alert)
            await session.flush()
            await hub.broadcast({"type": "alert", "alert": _alert_dict(alert)})
        elif breached and active is not None:
            active.last_seen = now
            active.value = spec_value
            if sev == "critical" and active.severity != "critical":
                active.severity = "critical"
                await hub.broadcast({"type": "alert", "alert": _alert_dict(active)})
        elif active is not None and alert_engine.resolved_for(metric_key, spec_value):
            active.status = "resolved"
            active.resolved_at = now
            await hub.broadcast({"type": "alert_resolved",
                                 "alert": _alert_dict(active)})


def _alert_dict(alert: Alert) -> dict:
    return {
        "id": alert.id,
        "device_id": alert.device_code,
        "device_code": alert.device_code,
        "metric": alert.metric,
        "severity": alert.severity,
        "value": alert.value,
        "threshold": alert.threshold,
        "message": alert.message,
        "status": alert.status,
        "created_at": alert.created_at,
        "resolved_at": alert.resolved_at,
        "simulation": True,
    }
