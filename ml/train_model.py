"""Train PM2.5/PM10 forecasting models + anomaly detector on stored readings.

Usage:  py -m ml.train_model
All training data is simulated.
"""
from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database import AsyncSessionLocal, engine, Base
from backend.app.forecasting import train_models


async def main() -> int:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        report = await train_models(session)
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
