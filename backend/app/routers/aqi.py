"""AQI endpoints: compute on demand, categories reference."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from ..aqi import BREAKPOINTS, CATEGORIES, compute_aqi, category_for

router = APIRouter(prefix="/api/aqi", tags=["aqi"])


class AQIRequest(BaseModel):
    pm2_5: float | None = None
    pm10: float | None = None
    co_ppm: float | None = None
    no2: float | None = None
    so2: float | None = None
    o3: float | None = None
    nh3: float | None = None


@router.post("/calculate")
async def calculate(req: AQIRequest):
    extra = {k: getattr(req, k) for k in ("no2", "so2", "o3", "nh3")
             if getattr(req, k) is not None}
    return compute_aqi(pm25=req.pm2_5, pm10=req.pm10, co_ppm=req.co_ppm,
                       extra=extra)


@router.get("/categories")
async def categories():
    return {"categories": [{"max": upper, "name": name}
                           for upper, name in CATEGORIES],
            "methodology": "CPCB National AQI",
            "simulation": True}


@router.get("/breakpoints")
async def breakpoints():
    return {"breakpoints": BREAKPOINTS, "simulation": True}
