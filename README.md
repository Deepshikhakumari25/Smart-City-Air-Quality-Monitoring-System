# AI-Enabled IoT-Based Smart City Air Quality & Pollution Monitoring System

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Repository:** https://github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System

> **Part 1 — Local Simulation Prototype.** Every sensor reading in this project is
> **simulated** (`"simulation": true` on every payload). No physical measurements
> are taken and no regulatory air-quality certification is claimed.
> Tagline: *Simulate. Monitor. Analyze. Predict.*

## Problem Statement

Cities need granular, real-time air-quality insight, but certified monitoring
networks are expensive and sparse. Low-cost IoT sensors drift, fail and need
field calibration — making raw deployments unreliable without a full
simulation → telemetry → analytics → alerting pipeline to design and validate
first.

## Objectives

- Simulate a five-node virtual ESP32 fleet with realistic sensor behaviour.
- Move telemetry over **real MQTT** into a persistent backend.
- Compute honest CPCB-method AQI *estimates* (never regulatory claims).
- Provide smart alerting, calibration records, analytics and ML forecasting.
- Deliver a professional, responsive dashboard for operators and citizens.

## Overview

A full-stack, industry-oriented prototype of a smart-city air-quality monitoring
platform. Five virtual ESP32 nodes (Residential, Industrial, Traffic Junction,
School, Green Zone) stream simulated sensor telemetry over **real MQTT** into a
FastAPI + SQLAlchemy backend with PostgreSQL/SQLite persistence, a CPCB-method AQI
engine, a configurable alert system, calibration records, analytics + ML
forecasting/anomaly detection, and a React dashboard with 15 pages.

## Features

- **5 virtual ESP32 nodes** with independent sensor models (MQ135, PMS5003, DHT22,
  virtual CO/CO2), noise, drift, missing readings, failure injection & recovery.
- **6 pollution scenarios**: clean air, moderate, traffic, industrial, dust, sudden spike.
- **Real MQTT** (Eclipse Mosquitto protocol): embedded broker for zero-install runs,
  or Docker Mosquitto + PostgreSQL via `docker-compose.yml`.
- **CPCB AQI engine**: pollutant breakpoints, sub-index interpolation, highest-valid
  sub-index; always displayed as *"Simulated AQI Estimate"*; CO₂ and the MQ135 gas
  proxy are excluded from official sub-indices.
- **Alert engine**: warn/crit thresholds, hysteresis, cooldown, dedup, ack/resolve,
  virtual RGB LED + buzzer state, offline detection.
- **Analytics & ML**: daily/weekly/monthly aggregates, station comparison, pollution
  heatmap, RandomForest PM2.5/PM10 forecasting (MAE/RMSE), IsolationForest anomalies.
- **Frontend**: React + Tailwind + Recharts + Leaflet/OpenStreetMap, dark/light theme,
  live WebSocket updates, virtual circuit simulator, enclosure view, calibration
  center, citizen dashboard.

## Architecture

```
Virtual ESP32 nodes (simulation/)          Backend (backend/)
  MQ135 / PMS5003 / DHT22 / CO / CO2   ──MQTT──▶  Subscriber → Ingestion
  VirtualFirmware (ADC/UART/LED/buzzer)        → PostgreSQL/SQLite
  scenarios.py                                  → AQI (CPCB) + Alerts
        │                                       → REST API + WebSocket
        ▼                                       → Analytics + ML
  airquality/{id}/data|status|alerts|commands        │
                                              Frontend (frontend/, React)
                                              served at http://localhost:8000
```

See `docs/architecture.md` for details.

## Technology Stack

| Layer | Tech |
|---|---|
| Simulation | Python 3.11+, paho-mqtt, amqtt (embedded broker) |
| Backend | FastAPI, SQLAlchemy 2 (async), aiosqlite / asyncpg, pandas, scikit-learn, joblib |
| Database | SQLite (dev default) or PostgreSQL 16 (docker-compose) |
| MQTT | Eclipse Mosquitto (Docker) or embedded amqtt broker |
| Frontend | React 18, react-router, Tailwind CSS v4, Recharts, Leaflet + OpenStreetMap |
| Frontend build | esbuild-wasm + @tailwindcss/cli (native bundler binaries blocked on this machine) |
| Tests | pytest, pytest-asyncio, Playwright (Edge/Chrome channel) |

## Screenshots

All captures are real, taken from the running application (`1440×900` desktop,
`390×844` mobile). Originals live alongside numbered evidence copies.

**Main dashboard & live views**

| Dashboard | Live Monitoring | Sensor Details | City Map |
|---|---|---|---|
| ![overview](screenshots/dashboard/01-main-dashboard.png) | ![live](screenshots/dashboard/02-live-air-quality.png) | ![sensor](screenshots/dashboard/03-pm25-pm10-monitoring.png) | ![map](screenshots/dashboard/04-smart-city-map.png) |

**Analytics & alerts**

| Station Comparison | Historical Trends | Forecast | Alert Center |
|---|---|---|---|
| ![stations](screenshots/dashboard/05-station-comparison.png) | ![history](screenshots/dashboard/06-historical-analytics.png) | ![forecast](screenshots/dashboard/07-pollution-forecast.png) | ![alerts](screenshots/dashboard/09-alert-center.png) |

**Virtual simulation evidence**

| Virtual ESP32 Circuit | Five Nodes | MQTT + JSON Payload | Failure & Recovery |
|---|---|---|---|
| ![circuit](screenshots/simulation/02-virtual-circuit.png) | ![nodes](screenshots/simulation/07-five-virtual-nodes.png) | ![mqtt](screenshots/simulation/05-mqtt-communication.png) | ![failure](screenshots/simulation/09-sensor-failure-recovery.png) |

| Pin Mapping | Enclosure | Calibration | Citizen Dashboard |
|---|---|---|---|
| ![pins](screenshots/simulation/03-sensor-pin-mapping.png) | ![enclosure](screenshots/simulation/11-virtual-enclosure.png) | ![cal](screenshots/simulation/12-calibration-interface.png) | ![citizen](screenshots/dashboard/10-citizen-dashboard.png) |

## Installation

Prerequisites: Python 3.11+ (`py` on Windows), Node.js 18+, Git.
Docker is optional (only for Mosquitto + PostgreSQL).

```powershell
# 1. Python dependencies
py -m pip install -r requirements.txt

# 2. Frontend dependencies + build
npm --prefix frontend install
npm --prefix frontend run build
```

Copy `.env.example` to `.env` if you want to change defaults (optional — sane
defaults are built in).

## Execution

**Option A — one command (Windows):**

```powershell
scripts\start_all.bat     # or scripts\start_all.ps1
```

**Option B — manual (two terminals):**

```powershell
# Terminal 1 — backend (embedded MQTT broker + API + serves frontend)
py -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# Terminal 2 — virtual ESP32 fleet
py -m simulation.runner
```

Then open **http://localhost:8000** — the dashboard, API docs (`/docs`) and
WebSocket live feed are all on the same origin.

Useful simulation flags: `--nodes AIR-001,AIR-003`, `--scenario traffic_pollution`,
`--interval 2`, `--duration 60`, `--inject-failures`.

### Docker mode (Mosquitto + PostgreSQL)

```powershell
docker compose up -d
# set EMBEDDED_MQTT_BROKER=0 and DATABASE_URL=postgresql+asyncpg://airquality:airquality@localhost:5432/airquality in .env
```

## API Documentation

Interactive docs: **http://localhost:8000/docs** (Swagger UI).

Key endpoints:

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | health check |
| GET | `/api/devices` | list nodes + last reading |
| GET | `/api/devices/{id}` | device detail |
| POST | `/api/devices/{id}/command?command=recover` | MQTT command |
| GET | `/api/readings/latest` | latest readings |
| GET | `/api/readings/{id}/history?hours=24` | history |
| GET | `/api/readings/export.csv` | CSV export |
| POST | `/api/ingest` | manual ingestion (testing) |
| GET/POST | `/api/alerts`, `/{id}/acknowledge`, `/{id}/resolve` | alert management |
| POST | `/api/aqi/calculate` | on-demand CPCB AQI |
| GET | `/api/analytics/{daily,weekly,monthly,stations,heatmap,forecast,anomalies}` | analytics |
| POST | `/api/analytics/train` | train ML models |
| GET/POST | `/api/calibration` | calibration records |
| GET | `/api/citizen/summary` | citizen dashboard data |
| GET | `/api/circuit`, `/api/circuit/enclosure` | virtual hardware models |
| WS | `/ws` | live reading/alert/status push |

## Tests

```powershell
py -m pytest tests -q           # 38 unit + API tests
py -m pytest tests/test_e2e.py -q   # Playwright E2E (needs backend+sim running)
```

Playwright uses installed Edge/Chrome (`channel="msedge"`) because downloaded
Chromium binaries are blocked by this machine's Application Control policy.

## Project Structure

```
backend/app/        FastAPI app: config, database, models, aqi, alerts,
                    ingestion, mqtt_subscriber, mqtt_broker, forecasting,
                    analytics, ws_hub, routers/
simulation/         virtual_esp32/ (node, firmware, sensors), scenarios.py,
                    nodes.py, mqtt_client.py, runner.py, circuit/
frontend/           React app (src/pages ×15, src/components) + scripts/ build
analytics/          report.py — offline analytics report generator
ml/                 train_model.py — model training CLI; models/ output
database/           mosquitto.conf, schema.sql reference
docs/               full documentation set
tests/              pytest unit/API + Playwright E2E
scripts/            start_all, capture_screenshots
screenshots/        real captures (dashboard/, simulation/, analytics/, alerts/)
```

## Limitations

- **Everything is simulated** — no physical sensors, no certified calibration,
  no regulatory AQI. The MQ135 "gas proxy" and virtual CO₂ are modeling
  conveniences, not measurements.
- AQI is a **Simulated AQI Estimate**: only PM2.5/PM10/CO sub-indices are
  computed; full CPCB 8-pollutant requirements are not met.
- SQLite is the default DB for zero-install runs; PostgreSQL requires Docker.
- The embedded MQTT broker (amqtt) is for local dev; production should use
  Eclipse Mosquitto.
- ML models train on simulated data only; forecasts are indicative.
- This machine's Application Control policy blocks native Node binaries, so the
  frontend builds with esbuild-wasm rather than Vite/Rollup.

## Future Scope

- Real ESP32 firmware (Arduino/ESP-IDF) publishing the same MQTT contract.
- Additional certified pollutant sensors (NO₂, SO₂, O₃, PM sensors with
  calibration certificates) for a full CPCB AQI.
- PostgreSQL + TimescaleDB for high-rate telemetry; Alembic migrations.
- Over-the-air model updates, edge inference on-device.
- Public alerts via SMS/email/webhooks, civic dashboards & ward-level APIs.
- Digital-twin calibration against reference monitors.

## License

MIT — see [LICENSE](LICENSE).
