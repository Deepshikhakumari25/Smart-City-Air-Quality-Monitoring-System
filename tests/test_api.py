"""API integration tests using httpx ASGI transport (no MQTT needed)."""
import os
import sys
import time

import pytest
import pytest_asyncio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DATABASE_URL",
                      "sqlite+aiosqlite:///./database/test_airquality.db")
os.environ.setdefault("EMBEDDED_MQTT_BROKER", "0")

import httpx
from sqlalchemy import delete

from backend.app.database import AsyncSessionLocal, Base, engine
from backend.app.main import app
from backend.app.models import Alert, Calibration, Device, Reading


@pytest_asyncio.fixture
async def client():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport,
                                 base_url="http://test") as c:
        yield c


def sample_payload(device="AIR-T1", pm25=40.0, pm10=70.0, co2=500.0):
    return {
        "device_id": device, "type": "data", "simulation": True,
        "timestamp": time.time(), "name": "Test Node", "zone": "test",
        "latitude": 28.6, "longitude": 77.2, "scenario": "clean_air",
        "available": True,
        "mq135": {"available": True, "simulation": True, "raw_adc": 2000,
                  "gas_proxy": 100.0, "aqi_proxy": 90},
        "pms5003": {"available": True, "simulation": True, "pm1_0": 15.0,
                    "pm2_5": pm25, "pm10": pm10, "unit": "ug/m3"},
        "dht22": {"available": True, "simulation": True, "temperature_c": 28.0,
                  "humidity_pct": 60.0},
        "co": {"available": True, "simulation": True, "co_ppm": 2.0},
        "co2": {"available": True, "simulation": True, "co2_ppm": co2},
        "firmware": {"firmware": "virtual-esp32-firmware/1.0"},
    }


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_ingest_and_readings(client):
    r = await client.post("/api/ingest", json=sample_payload())
    assert r.status_code == 200 and r.json()["ok"] is True

    r = await client.get("/api/readings/latest?limit=10")
    data = r.json()
    assert data["count"] == 1
    rd = data["readings"][0]
    assert rd["device_code"] == "AIR-T1"
    assert rd["simulation"] is True
    assert rd["aqi"] is not None


@pytest.mark.asyncio
async def test_devices_list(client):
    await client.post("/api/ingest", json=sample_payload())
    r = await client.get("/api/devices")
    assert r.status_code == 200
    devs = r.json()["devices"]
    assert any(d["device_id"] == "AIR-T1" for d in devs)


@pytest.mark.asyncio
async def test_alert_created_on_breach(client):
    await client.post("/api/ingest",
                      json=sample_payload(pm25=150.0, co2=1200.0))
    r = await client.get("/api/alerts?status=active")
    alerts = r.json()["alerts"]
    metrics = {a["metric"] for a in alerts}
    assert "pm2_5" in metrics
    assert "co2" in metrics


@pytest.mark.asyncio
async def test_alert_ack_resolve(client):
    await client.post("/api/ingest",
                      json=sample_payload(pm25=150.0, co2=1200.0))
    alerts = (await client.get("/api/alerts?status=active")).json()["alerts"]
    aid = alerts[0]["id"]
    r = await client.post(f"/api/alerts/{aid}/acknowledge")
    assert r.json()["alert"]["status"] == "acknowledged"
    r = await client.post(f"/api/alerts/{aid}/resolve")
    assert r.json()["alert"]["status"] == "resolved"


@pytest.mark.asyncio
async def test_aqi_calculate(client):
    r = await client.post("/api/aqi/calculate",
                          json={"pm2_5": 120, "pm10": 200, "co_ppm": 6})
    data = r.json()
    assert data["label"] == "Simulated AQI Estimate"
    assert data["aqi"] == 300.0


@pytest.mark.asyncio
async def test_citizen_summary(client):
    await client.post("/api/ingest", json=sample_payload())
    r = await client.get("/api/citizen/summary")
    data = r.json()
    assert data["simulation"] is True
    assert "zones" in data


@pytest.mark.asyncio
async def test_analytics_daily(client):
    for _ in range(3):
        await client.post("/api/ingest", json=sample_payload())
    r = await client.get("/api/analytics/daily?days=1")
    assert r.status_code == 200
    assert "periods" in r.json()


@pytest.mark.asyncio
async def test_csv_export(client):
    await client.post("/api/ingest", json=sample_payload())
    r = await client.get("/api/readings/export.csv?hours=24")
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    assert "AIR-T1" in r.text


@pytest.mark.asyncio
async def test_circuit_model(client):
    r = await client.get("/api/circuit")
    data = r.json()
    assert data["simulation"] is True
    assert data["pin_map"]["MQ135_AO"]["gpio"] == 34
    assert data["pin_map"]["BUZZER"]["gpio"] == 18


@pytest.mark.asyncio
async def test_calibration(client):
    await client.post("/api/ingest", json=sample_payload())
    r = await client.post("/api/calibration", json={
        "device_code": "AIR-T1", "sensor": "PMS5003",
        "reference_value": 35.0})
    assert r.status_code == 200
    assert "offset" in r.json()["calibration"]
    r = await client.get("/api/calibration?device_code=AIR-T1")
    assert r.json()["count"] == 1


@pytest.mark.asyncio
async def test_validation_rejects_non_simulation(client):
    bad = sample_payload()
    bad["simulation"] = False
    r = await client.post("/api/ingest", json=bad)
    assert r.json()["ok"] is False
