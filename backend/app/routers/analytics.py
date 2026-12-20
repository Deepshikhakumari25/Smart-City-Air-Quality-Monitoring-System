"""Analytics endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from .. import analytics as an
from ..database import get_db

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/daily")
async def daily(days: int = Query(7, gt=0, le=365),
                device_code: str | None = None,
                db: AsyncSession = Depends(get_db)):
    return await an.daily_stats(db, days=days, device_code=device_code)


@router.get("/weekly")
async def weekly(weeks: int = Query(8, gt=0, le=104),
                 device_code: str | None = None,
                 db: AsyncSession = Depends(get_db)):
    return await an.weekly_stats(db, weeks=weeks, device_code=device_code)


@router.get("/monthly")
async def monthly(months: int = Query(6, gt=0, le=60),
                  device_code: str | None = None,
                  db: AsyncSession = Depends(get_db)):
    return await an.monthly_stats(db, months=months, device_code=device_code)


@router.get("/stations")
async def stations(hours: float = Query(24, gt=0, le=24 * 90),
                   db: AsyncSession = Depends(get_db)):
    return await an.station_comparison(db, hours=hours)


@router.get("/heatmap")
async def heatmap(hours: float = Query(168, gt=0, le=24 * 90),
                  db: AsyncSession = Depends(get_db)):
    return await an.pollution_heatmap(db, hours=hours)


@router.get("/forecast")
async def forecast(horizon: int = Query(6, gt=0, le=48),
                   device_code: str | None = None,
                   db: AsyncSession = Depends(get_db)):
    from .. import forecasting
    return await forecasting.predict_pollution(db, device_code=device_code,
                                               horizon=horizon)


@router.post("/train")
async def train(db: AsyncSession = Depends(get_db)):
    from .. import forecasting
    return await forecasting.train_models(db)


@router.get("/anomalies")
async def anomalies(limit: int = Query(50, le=500),
                    db: AsyncSession = Depends(get_db)):
    from .. import forecasting
    return await forecasting.detect_anomalies(db, limit=limit)
