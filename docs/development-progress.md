# Development Progress

## Phase 1 — Environment & Structure ✅
- Python 3.14.6 (`py`), Node 26, npm 11, Git 2.55, Docker CLI (daemon not running → embedded broker + SQLite used for local run; docker-compose provided for Mosquitto+Postgres).
- ~23 GB free disk, 16 GB RAM.
- Created full directory structure, README/LICENSE/.gitignore/.env.example/docker-compose.yml/requirements.txt/package.json.
- Note: Windows Application Control policy blocks native `.node`/`.exe` binaries → Vite/Rollup unusable; frontend builds with **esbuild-wasm** + @tailwindcss/cli instead (see frontend/scripts/).

## Phase 2 — Virtual ESP32 & Sensors ✅
- `simulation/virtual_esp32/sensors/`: MQ135 (ADC proxy), PMS5003 (PM1/2.5/10 UART), DHT22 (temp/humidity), virtual CO & CO2.
- Noise, drift, missing readings, failure injection, recovery, timestamps, health reports.
- `simulation/scenarios.py`: clean_air, moderate_pollution, traffic_pollution, industrial_pollution, dust_pollution, sudden_spike + per-node baselines.
- 5 nodes: AIR-001..005 (Residential, Industrial, Traffic, School, Green).
- Every payload carries `"simulation": true`.

## Phase 3 — Virtual Circuit & Firmware ✅
- `simulation/virtual_esp32/firmware.py`: pin map (GPIO34/4/16/17/25/26/27/18), virtual ADC, UART frames, LED/buzzer state machine, heartbeat, logs.
- `simulation/circuit/circuit_model.py`: component/wire model + enclosure model served via `/api/circuit`.

## Phase 4 — MQTT ✅
- Eclipse Mosquitto via docker-compose; **embedded amqtt broker** runs inside backend when `EMBEDDED_MQTT_BROKER=1` (default) so no Docker needed.
- Topics `airquality/{id}/{data,status,alerts,commands}`, JSON, QoS configurable, reconnect + validation in `backend/app/mqtt_subscriber.py` + `simulation/mqtt_client.py`.

## Phase 5 — Backend ✅
- FastAPI + SQLAlchemy async; SQLite default (`sqlite+aiosqlite`), Postgres-ready (`postgresql+asyncpg`).
- Tables: devices, readings (indexed), alerts, calibrations.
- REST: devices, readings (+CSV export), alerts (ack/resolve), aqi, analytics, calibration, citizen, circuit. WebSocket `/ws` live push. Offline sweeper.

## Phase 6 — Frontend ✅ (build verified)
- React 18 + react-router + Tailwind v4 + Recharts + Leaflet/OSM via **esbuild-wasm** bundler.
- 15 pages implemented; dark/light theme; "Virtual Simulation Prototype" badge.

## Phase 7 — AQI ✅
- `backend/app/aqi.py`: CPCB breakpoints, sub-index interpolation, max-valid-sub-index, unit handling, CO ppm→mg/m³.
- CO₂ excluded; MQ135 proxy excluded; always labelled "Simulated AQI Estimate".

## Phase 8 — Alerts ✅
- `backend/app/alerts.py` + ingestion integration: warn/crit thresholds, moderate band, hysteresis resolution, dedup keys, active-alert updates, ack/resolve API, offline detection.

## Phase 9 — Calibration & Enclosure ✅
- `/api/calibration` records + frontend Calibration Center; `/api/circuit/enclosure` + Enclosure page (placement, airflow, maintenance).

## Phase 10 — Analytics & ML ✅
- pandas daily/weekly/monthly aggregates, station comparison, heatmap.
- scikit-learn RandomForest PM2.5/PM10 forecasters + IsolationForest anomaly detection; MAE/RMSE on train/test split; models in `ml/models/`; all data simulated.

## Phase 11 — Multi-node ✅
- 5 nodes over MQTT → central backend → map, comparisons, health, citizen dashboard.

## Phase 12 — Testing ✅
- 38 pytest unit/API tests + 6 Playwright E2E tests — **44 passed**.
- Playwright uses installed Edge channel (Chromium blocked by App Control).

## Phase 13 — Documentation ✅
- All 16 docs files + README written.

## Phase 14 — Verification ✅
- Backend + embedded MQTT broker + simulator + built frontend verified live.
- ML trained on 601 simulated readings (PM2.5 MAE 0.512, PM10 MAE 0.247).
- 15 real screenshots captured; SPA fallback verified; git repo initialized
  and Part 1 committed. See docs/part-1-completion-report.md.

**PART 1 COMPLETE — stopping before GitHub publishing / social graphics (Part 2).**
