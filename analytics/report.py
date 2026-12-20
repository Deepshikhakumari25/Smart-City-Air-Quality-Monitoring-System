"""Generate an analytics summary report from stored readings.

Usage:  py -m analytics.report [--hours 24] [--out analytics/report.txt]
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.analytics import (daily_stats, station_comparison,
                                   weekly_stats)
from backend.app.database import AsyncSessionLocal


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    async with AsyncSessionLocal() as session:
        stations = await station_comparison(session, hours=args.hours)
        daily = await daily_stats(session, days=7)
        weekly = await weekly_stats(session, weeks=4)

    lines = [
        "Smart City Air Quality - Analytics Report (SIMULATED DATA)",
        "=" * 60,
        f"Window: last {args.hours}h for station comparison",
        "",
        "Station comparison:",
    ]
    for s in stations.get("stations", []):
        lines.append(
            f"  {s['device_code']}: PM2.5 avg {s['pm25_mean']} µg/m³, "
            f"AQI est {s['aqi_mean']}, readings {s['readings']}")
    lines += ["", "Daily aggregates (7d):"]
    for i, p in enumerate(daily.get("periods", [])):
        pm = daily["metrics"].get("pm2_5", [None] * len(daily["periods"]))[i]
        aqi = daily["metrics"].get("aqi", [None] * len(daily["periods"]))[i]
        lines.append(f"  {p}: PM2.5 avg {pm}, AQI est {aqi}")
    lines += ["", "Note: all values are simulated estimates."]

    text = "\n".join(lines)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
