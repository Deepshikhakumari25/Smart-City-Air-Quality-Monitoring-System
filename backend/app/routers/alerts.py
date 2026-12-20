"""Alert endpoints: list, acknowledge, resolve."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..ingestion import _alert_dict
from ..models import Alert

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("")
async def list_alerts(db: AsyncSession = Depends(get_db),
                      status: str | None = None,
                      device_code: str | None = None,
                      limit: int = 200):
    q = select(Alert).order_by(Alert.created_at.desc()).limit(limit)
    if status:
        q = q.where(Alert.status == status)
    if device_code:
        q = q.where(Alert.device_code == device_code)
    res = await db.execute(q)
    alerts = res.scalars().all()
    return {"alerts": [_alert_dict(a) for a in alerts],
            "count": len(alerts), "simulation": True}


@router.post("/{alert_id}/acknowledge")
async def acknowledge(alert_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = res.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "alert not found")
    alert.status = "acknowledged"
    await db.commit()
    return {"ok": True, "alert": _alert_dict(alert)}


@router.post("/{alert_id}/resolve")
async def resolve(alert_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = res.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "alert not found")
    alert.status = "resolved"
    alert.resolved_at = time.time()
    await db.commit()
    return {"ok": True, "alert": _alert_dict(alert)}


@router.get("/summary")
async def alert_summary(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Alert))
    alerts = res.scalars().all()
    summary = {"active": 0, "acknowledged": 0, "resolved": 0,
               "by_severity": {}, "by_metric": {}}
    for a in alerts:
        summary[a.status] = summary.get(a.status, 0) + 1
        summary["by_severity"][a.severity] = \
            summary["by_severity"].get(a.severity, 0) + 1
        summary["by_metric"][a.metric] = \
            summary["by_metric"].get(a.metric, 0) + 1
    return {"summary": summary, "simulation": True}
