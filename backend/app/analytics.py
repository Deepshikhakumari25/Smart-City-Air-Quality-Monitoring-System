"""Analytics: daily/weekly/monthly stats, station comparison, heatmaps.

All data is simulated. Uses pandas over stored readings.
"""
from __future__ import annotations

import time

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Reading

METRICS = ["pm1_0", "pm2_5", "pm10", "temperature_c", "humidity_pct",
           "gas_proxy", "co_ppm", "co2_ppm", "aqi"]


async def _load_df(session: AsyncSession, hours: float | None = None,
                   device_code: str | None = None) -> pd.DataFrame:
    q = select(Reading).order_by(Reading.timestamp)
    if device_code:
        q = q.where(Reading.device_code == device_code)
    res = await session.execute(q)
    rows = res.scalars().all()
    if not rows:
        return pd.DataFrame()
    data = [{
        "device_code": r.device_code,
        "ts": pd.to_datetime(r.timestamp, unit="s", utc=True),
        "pm1_0": r.pm1_0, "pm2_5": r.pm2_5, "pm10": r.pm10,
        "temperature_c": r.temperature_c, "humidity_pct": r.humidity_pct,
        "gas_proxy": r.gas_proxy, "co_ppm": r.co_ppm, "co2_ppm": r.co2_ppm,
        "aqi": r.aqi, "aqi_category": r.aqi_category,
    } for r in rows]
    df = pd.DataFrame(data)
    if hours:
        cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=hours)
        df = df[df["ts"] >= cutoff]
    return df


def _agg(df: pd.DataFrame, freq: str) -> dict:
    if df.empty:
        return {"periods": [], "metrics": {}}
    df = df.set_index("ts")
    out_periods = []
    out_metrics: dict[str, list] = {m: [] for m in METRICS}
    cats: dict[str, list] = {}
    for period, g in df.groupby(pd.Grouper(freq=freq)):
        out_periods.append(period.isoformat())
        for m in METRICS:
            out_metrics[m].append(round(float(g[m].mean()), 2)
                                  if g[m].notna().any() else None)
        cats.setdefault("aqi_category", []).append(
            g["aqi_category"].mode().iloc[0] if len(g) else None)
    result = {"freq": freq, "periods": out_periods, "metrics": out_metrics,
              "simulation": True}
    if cats:
        result["aqi_category"] = cats["aqi_category"]
    return result


async def daily_stats(session: AsyncSession, days: int = 7,
                      device_code: str | None = None) -> dict:
    df = await _load_df(session, hours=days * 24, device_code=device_code)
    return _agg(df, "D")


async def weekly_stats(session: AsyncSession, weeks: int = 8,
                       device_code: str | None = None) -> dict:
    df = await _load_df(session, hours=weeks * 24 * 7, device_code=device_code)
    return _agg(df, "W")


async def monthly_stats(session: AsyncSession, months: int = 6,
                        device_code: str | None = None) -> dict:
    df = await _load_df(session, hours=months * 24 * 30, device_code=device_code)
    return _agg(df, "ME")


async def station_comparison(session: AsyncSession, hours: float = 24) -> dict:
    df = await _load_df(session, hours=hours)
    if df.empty:
        return {"stations": [], "simulation": True}
    stats = df.groupby("device_code").agg(
        pm25_mean=("pm2_5", "mean"), pm25_max=("pm2_5", "max"),
        pm10_mean=("pm10", "mean"), aqi_mean=("aqi", "mean"),
        temp_mean=("temperature_c", "mean"),
        co2_mean=("co2_ppm", "mean"),
        readings=("pm2_5", "count"),
    ).reset_index()
    stats["pm25_mean"] = stats["pm25_mean"].round(2)
    stats["pm10_mean"] = stats["pm10_mean"].round(2)
    stats["aqi_mean"] = stats["aqi_mean"].round(1)
    stats["temp_mean"] = stats["temp_mean"].round(1)
    stats["co2_mean"] = stats["co2_mean"].round(0)
    return {"hours": hours, "stations": stats.to_dict("records"),
            "simulation": True}


async def pollution_heatmap(session: AsyncSession, hours: float = 168) -> dict:
    """Hour-of-day x day-of-week mean PM2.5 matrix."""
    df = await _load_df(session, hours=hours)
    if df.empty:
        return {"matrix": [], "hours": [], "days": [], "simulation": True}
    df["hour"] = df["ts"].dt.hour
    df["dow"] = df["ts"].dt.dayofweek
    pivot = df.pivot_table(index="dow", columns="hour",
                           values="pm2_5", aggfunc="mean").round(1)
    return {
        "matrix": pivot.fillna(0).values.tolist(),
        "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "hours": list(range(24)),
        "metric": "pm2_5",
        "unit": "ug/m3",
        "simulation": True,
    }


async def recent_readings(session: AsyncSession, limit: int = 100,
                          device_code: str | None = None) -> list[dict]:
    q = select(Reading).order_by(Reading.timestamp.desc()).limit(limit)
    if device_code:
        q = q.where(Reading.device_code == device_code)
    res = await session.execute(q)
    return [_reading_dict(r) for r in res.scalars().all()]


def _reading_dict(r: Reading) -> dict:
    return {
        "id": r.id, "device_code": r.device_code, "timestamp": r.timestamp,
        "iso_timestamp": r.iso_timestamp, "simulation": r.simulation,
        "pm1_0": r.pm1_0, "pm2_5": r.pm2_5, "pm10": r.pm10,
        "temperature_c": r.temperature_c, "humidity_pct": r.humidity_pct,
        "gas_proxy": r.gas_proxy, "aqi_proxy": r.aqi_proxy,
        "co_ppm": r.co_ppm, "co2_ppm": r.co2_ppm,
        "aqi": r.aqi, "aqi_category": r.aqi_category, "aqi_label": r.aqi_label,
    }
