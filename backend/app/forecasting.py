"""ML forecasting: PM2.5 / PM10 prediction and anomaly detection.

Uses scikit-learn on *simulated* historical readings. Models are persisted
under ml/models/. MAE/RMSE are reported on a proper train/test split.
"""
from __future__ import annotations

import os
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Reading

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "ml", "models")
os.makedirs(MODELS_DIR, exist_ok=True)

FEATURES = ["pm1_0", "pm10", "temperature_c", "humidity_pct",
            "gas_proxy", "co_ppm", "co2_ppm", "hour", "dow"]
TARGETS = ["pm2_5", "pm10"]


def _frame_from_rows(rows: list[Reading]) -> pd.DataFrame:
    data = [{
        "device_code": r.device_code,
        "ts": pd.to_datetime(r.timestamp, unit="s", utc=True),
        "pm1_0": r.pm1_0, "pm2_5": r.pm2_5, "pm10": r.pm10,
        "temperature_c": r.temperature_c, "humidity_pct": r.humidity_pct,
        "gas_proxy": r.gas_proxy, "co_ppm": r.co_ppm, "co2_ppm": r.co2_ppm,
    } for r in rows]
    df = pd.DataFrame(data)
    if df.empty:
        return df
    df["hour"] = df["ts"].dt.hour
    df["dow"] = df["ts"].dt.dayofweek
    return df


def _prepare(df: pd.DataFrame, target: str):
    df = df.dropna(subset=[target] + FEATURES)
    X = df[FEATURES].astype(float)
    y = df[target].astype(float)
    return X, y


async def train_models(session: AsyncSession) -> dict:
    """Train PM2.5/PM10 forecasters + anomaly detector on stored readings."""
    res = await session.execute(select(Reading).order_by(Reading.timestamp))
    df = _frame_from_rows(res.scalars().all())
    report: dict = {"simulation": True, "samples": int(len(df)), "models": {}}
    if len(df) < 30:
        report["error"] = "Not enough readings to train (need >= 30)"
        return report

    for target in TARGETS:
        X, y = _prepare(df, target)
        if len(X) < 30:
            continue
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2,
                                              shuffle=False)
        model = RandomForestRegressor(n_estimators=60, max_depth=8,
                                      random_state=42, n_jobs=-1)
        model.fit(Xtr, ytr)
        pred = model.predict(Xte)
        mae = float(mean_absolute_error(yte, pred))
        rmse = float(np.sqrt(mean_squared_error(yte, pred)))
        joblib.dump(model, os.path.join(MODELS_DIR, f"{target}_model.pkl"))
        report["models"][target] = {
            "mae": round(mae, 3), "rmse": round(rmse, 3),
            "train_samples": len(Xtr), "test_samples": len(Xte),
            "features": FEATURES,
        }

    # Anomaly detector on feature space
    X_all = df[FEATURES].astype(float).fillna(df[FEATURES].mean())
    if len(X_all) >= 30:
        iso = IsolationForest(contamination=0.05, random_state=42, n_jobs=-1)
        iso.fit(X_all)
        joblib.dump(iso, os.path.join(MODELS_DIR, "anomaly_model.pkl"))
        report["models"]["anomaly"] = {"algorithm": "IsolationForest",
                                       "contamination": 0.05}
    return report


def _load_model(name: str):
    path = os.path.join(MODELS_DIR, f"{name}_model.pkl")
    if not os.path.exists(path):
        return None
    return joblib.load(path)


async def predict_pollution(session: AsyncSession, device_code: str | None = None,
                            horizon: int = 1) -> dict:
    """Predict next `horizon` steps of PM2.5/PM10 for a device using its
    latest readings as features."""
    q = select(Reading).order_by(Reading.timestamp.desc()).limit(50)
    if device_code:
        q = q.where(Reading.device_code == device_code)
    res = await session.execute(q)
    rows = list(res.scalars().all())
    if not rows:
        return {"error": "no readings", "simulation": True}

    latest = rows[0]
    now = pd.Timestamp.now(tz="UTC")
    feat_row = {
        "pm1_0": latest.pm1_0 or 0, "pm10": latest.pm10 or 0,
        "temperature_c": latest.temperature_c or 0,
        "humidity_pct": latest.humidity_pct or 0,
        "gas_proxy": latest.gas_proxy or 0, "co_ppm": latest.co_ppm or 0,
        "co2_ppm": latest.co2_ppm or 0,
        "hour": now.hour, "dow": now.dayofweek,
    }
    X = pd.DataFrame([feat_row])[FEATURES].astype(float)

    out = {"device_code": device_code or latest.device_code,
           "horizon_steps": horizon, "simulation": True,
           "trained_on": "simulated readings", "predictions": {}}
    for target in TARGETS:
        model = _load_model(target)
        if model is None:
            out["predictions"][target] = {"error": "model not trained"}
            continue
        preds = []
        current = X.copy()
        for _ in range(horizon):
            p = float(model.predict(current)[0])
            preds.append(round(max(0.0, p), 1))
            # naive autoregressive update for next step (only features)
            current = current.copy()
            current["pm1_0"] = preds[-1] * 0.7
            if target == "pm10":
                current["pm10"] = preds[-1]
        out["predictions"][target] = {"values": preds,
                                      "unit": "ug/m3"}
    return out


async def detect_anomalies(session: AsyncSession, limit: int = 50) -> dict:
    res = await session.execute(select(Reading).order_by(Reading.timestamp.desc()).limit(limit))
    rows = res.scalars().all()
    model = _load_model("anomaly")
    if model is None or not rows:
        return {"anomalies": [], "simulation": True,
                "note": "anomaly model not trained yet"}
    df = _frame_from_rows(list(rows))
    X = df[FEATURES].astype(float).fillna(df[FEATURES].mean())
    preds = model.predict(X)
    scores = model.score_samples(X)
    anomalies = []
    for (_, row), p, s in zip(df.iterrows(), preds, scores):
        if p == -1:
            anomalies.append({
                "device_code": row["device_code"],
                "ts": row["ts"].isoformat() if hasattr(row["ts"], "isoformat") else str(row["ts"]),
                "pm2_5": row.get("pm2_5"), "pm10": row.get("pm10"),
                "score": round(float(s), 4),
            })
    return {"anomalies": anomalies, "checked": len(rows),
            "simulation": True}
