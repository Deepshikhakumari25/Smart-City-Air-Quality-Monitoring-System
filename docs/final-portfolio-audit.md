# Final Portfolio Audit — Part 2

Audit date: 2026-12-20 · Branch: `master` · Repo:
https://github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System

## Implemented features

| Module | Status | Evidence |
|---|---|---|
| Virtual ESP32 fleet (5 nodes) | Working | AIR-001…005 publishing live telemetry; `simulation: true` on every payload |
| Virtual sensors (MQ135, PMS5003, DHT22, CO, CO₂) | Working | Noise, drift, missing readings, failure injection & recovery verified |
| Virtual circuit & firmware | Working | GPIO pin map, virtual ADC/UART, firmware logs, heartbeat, RGB LED + buzzer state machine |
| MQTT communication | Working | Real broker capture: 25+ messages on `airquality/{id}/{data,status}`; QoS, reconnect, validation |
| Backend (FastAPI) | Working | 30+ REST endpoints, WebSocket push, CSV export, `/docs` Swagger, offline sweeper |
| Frontend (React) | Working | All 15 pages; dark/light theme; live updates; served by backend on :8000 |
| CPCB AQI engine | Working | Breakpoint tables, sub-index interpolation, highest-valid-sub-index; always labelled *"Simulated AQI Estimate"*; CO₂ & MQ135 proxy excluded |
| Alert system | Working | Demo thresholds, hysteresis, dedup, ack/resolve, cooldown, offline alerts, virtual actuators |
| Calibration | Working | Reference/simulated readings, offset, before/after, drift, history, reminders — labelled non-certified |
| Analytics & ML | Working | Daily/weekly/monthly stats, station comparison, heatmap; RandomForest PM2.5/PM10 + IsolationForest anomalies |
| Multi-node smart city | Working | Central monitoring, station map (Leaflet/OSM), health, offline detection, citizen dashboard |

## Five virtual nodes

| Node | Zone | Scenario | Status |
|---|---|---|---|
| AIR-001 | Residential | clean_air | Online |
| AIR-002 | Industrial | industrial_pollution | Online |
| AIR-003 | Traffic Junction | traffic_pollution | Online |
| AIR-004 | School | moderate_pollution | Online |
| AIR-005 | Green | clean_air | Online |

## Verification matrix (honest status)

| Path | Status |
|---|---|
| **SQLite** (dev default) | ✅ Verified — used for all local runs & tests |
| **PostgreSQL** | ⚠️ Provided via `docker-compose.yml` + SQLAlchemy URL config; **not runtime-verified** (Docker daemon unavailable on this machine) |
| **Embedded MQTT** (amqtt in-process) | ✅ Verified — default mode, real pub/sub captured |
| **Eclipse Mosquitto (Docker)** | ⚠️ Provided via `docker-compose.yml` + `database/mosquitto.conf`; **not runtime-verified** (Docker daemon unavailable) |

## Test results

- `py -m pytest tests -q` → **44 passed** (38 unit/API + 6 Playwright E2E in
  real Edge/Chromium channel). No fabricated results.
- GitHub Actions CI (`.github/workflows/ci.yml`): **both jobs green** —
  `Backend tests (pytest)` ✅ and `Frontend build (esbuild-wasm + Tailwind)` ✅
  on run `50613312839`.

## ML evaluation (trained on 601 simulated readings)

| Model | MAE | RMSE |
|---|---|---|
| PM2.5 forecaster (RandomForest) | 0.512 | 0.703 |
| PM10 forecaster (RandomForest) | 0.247 | 0.729 |

Proper train/test split; all training data is simulated — stated in docs.

## Screenshot inventory

- `screenshots/simulation/` — **12 numbered evidence captures** + original
  captures + raw evidence (`mqtt_capture.json`, `failure_evidence.json`,
  `circuit_api.json`, `devices_api.json`, `scenarios_api.json`,
  `evidence-*.html`).
- `screenshots/dashboard/` — **12 numbered app captures** + originals.
- `screenshots/analytics/`, `screenshots/alerts/` — analytics & alert shots.
- `screenshots/LinkedIn/` — **7 graphics**, 1200×627 px ✅
- `screenshots/Instagram/` — **5 graphics**, 1080×1350 px ✅
- `screenshots/contact-sheet.png` — internal visual review sheet.
- `screenshots/architecture/` — reserved (diagrams live in docs/README).

## GitHub

- URL: https://github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System
- Public repo created via `gh`; pushed with normal `git push` (no force-push).
- Commits: `04932bf` (Part 1), `65187e7` (progress), `ba9f1c5` (Part 2
  portfolio), `6f88693` (screenshot evidence fix) + audit-doc commit.
- Secrets scan: clean — no `.env`, credentials or keys committed;
  `.env.example` contains placeholders only.
- License: MIT. README: full sections incl. problem statement, objectives,
  architecture, screenshots, install/run, API, tests, limitations, roadmap.

## Known limitations

- All data is simulated; no physical sensors were used or claimed.
- "Simulated AQI Estimate" is not a regulatory CPCB certification.
- MQ135 gas proxy is an index proxy, not a certified pollutant measurement.
- ML models are small RandomForest/IsolationForest estimators trained on
  simulated data — indicative, not production-grade.
- PostgreSQL + Mosquitto Docker path is configured but unverified locally.
- Forecast horizon is short; no external weather/traffic data fusion.
- Single-machine deployment; no auth/multi-tenancy (demo scope).

## Remaining blockers

- None for publication. Docker-based verification (Postgres/Mosquitto)
  requires a running Docker daemon — deferred, documented as unverified.
