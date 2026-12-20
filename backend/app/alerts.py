"""Alert engine: configurable thresholds, severity, hysteresis, cooldown,
deduplication, acknowledgement and resolution.

Thresholds are demonstration values - NOT universal health standards.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from .config import get_settings

settings = get_settings()

# metric -> (warn_threshold, crit_threshold, unit)
THRESHOLDS: dict[str, tuple[float, float, str]] = {
    "pm2_5": (settings.alert_pm25_warn, settings.alert_pm25_crit, "ug/m3"),
    "pm10": (settings.alert_pm10_warn, settings.alert_pm10_crit, "ug/m3"),
    "co2": (settings.alert_co2_warn, settings.alert_co2_crit, "ppm"),
    "co": (settings.alert_co_warn, settings.alert_co_crit, "ppm"),
    "gas_proxy": (settings.alert_gas_warn, settings.alert_gas_crit, "proxy"),
    "temperature_c": (settings.alert_temp_warn, settings.alert_temp_crit, "C"),
}

HYSTERESIS = 0.10          # 10% below threshold required to resolve
COOLDOWN_S = 300.0         # 5 min between repeat alerts of same key
OFFLINE_TIMEOUT_S = 90.0   # device offline if silent this long


def severity_for(metric: str, value: float) -> str | None:
    """Return 'critical' | 'high' | 'moderate' | None for a metric value.

    'high' corresponds to crossing the warn threshold; 'critical' to the
    crit threshold. (moderate reserved for near-threshold band.)
    """
    spec = THRESHOLDS.get(metric)
    if spec is None or value is None:
        return None
    warn, crit, _ = spec
    if value >= crit:
        return "critical"
    if value >= warn:
        return "high"
    if value >= warn * 0.85:
        return "moderate"
    return None


def resolved_for(metric: str, value: float) -> bool:
    """Hysteresis: alert resolves only when value drops below threshold*(1-h)."""
    spec = THRESHOLDS.get(metric)
    if spec is None or value is None:
        return True
    warn, crit, _ = spec
    return value < warn * (1 - HYSTERESIS)


@dataclass
class AlertEvent:
    device_code: str
    metric: str
    severity: str
    value: float | None
    threshold: float | None
    message: str
    dedup_key: str
    simulation: bool = True


def evaluate_reading(device_code: str, reading: dict) -> list[AlertEvent]:
    """Evaluate one sensor reading dict against all thresholds.

    Returns AlertEvents for metrics currently in breach. Resolution is
    handled by the caller comparing against active alerts.
    """
    events: list[AlertEvent] = []
    metric_map = {
        "pm2_5": reading.get("pm2_5"),
        "pm10": reading.get("pm10"),
        "co2": reading.get("co2_ppm"),
        "co": reading.get("co_ppm"),
        "gas_proxy": (reading.get("mq135") or {}).get("gas_proxy")
        if isinstance(reading.get("mq135"), dict) else None,
        "temperature_c": (reading.get("dht22") or {}).get("temperature_c")
        if isinstance(reading.get("dht22"), dict) else None,
    }
    # Flat reading form (from DB row or API) also supported
    for key in ("pm2_5", "pm10", "co_ppm", "co2_ppm", "gas_proxy", "temperature_c"):
        if key in reading and reading.get(key) is not None:
            metric_map[key] = reading[key]
    metric_map["co2"] = metric_map.get("co2_ppm")
    metric_map["co"] = metric_map.get("co_ppm")

    for metric, value in metric_map.items():
        sev = severity_for(metric, value)
        if sev is None:
            continue
        warn, crit, unit = THRESHOLDS[metric]
        threshold = crit if sev == "critical" else warn
        events.append(AlertEvent(
            device_code=device_code,
            metric=metric,
            severity=sev,
            value=value,
            threshold=threshold,
            message=(f"{device_code}: {metric}={value}{unit} exceeded "
                     f"{sev} threshold {threshold}{unit} (demo threshold)"),
            dedup_key=f"{device_code}:{metric}",
        ))
    return events


def offline_after_seconds() -> float:
    return OFFLINE_TIMEOUT_S
