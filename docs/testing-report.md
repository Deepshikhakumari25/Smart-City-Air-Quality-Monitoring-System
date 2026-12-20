# Testing Report

Date: 2026-12-20 · Environment: Windows, Python 3.14.6, Node 26.

## Unit & API tests — `py -m pytest tests -q`

**Result: 38 passed, 0 failed (~4–6 s).**

| File | Coverage |
|---|---|
| `test_aqi.py` (10) | CPCB breakpoints, interpolation, boundaries, missing/partial data, categories, CO conversion, gas-proxy exclusion |
| `test_sensors.py` (7) | MQ135/PMS5003/DHT22/CO/CO2 fields, ranges, failure mode, determinism |
| `test_alerts.py` (5) | severity levels, moderate band, hysteresis, nested+flat evaluation, dedup keys |
| `test_simulation.py` (5) | 5 nodes defined, payload flags, scenarios, heartbeat/health, recovery |
| `test_api.py` (11) | health, ingest→readings→devices, alert create/ack/resolve, AQI calculate, citizen summary, analytics, CSV export, circuit model, calibration, non-simulation rejection |

## End-to-end tests — `py -m pytest tests/test_e2e.py -q`

**Result: 6 passed (~7 s)** against the live system (backend + simulator +
built frontend on http://localhost:8000), using Playwright with the installed
Edge channel (downloaded Chromium is blocked by Application Control).

Pages verified: Overview, Live Monitoring, City Map (Leaflet), Alert Center,
Citizen Dashboard, Circuit Simulator (SVG + GPIO34 pin map).

## Manual verification performed

- `GET /api/health` → `{"status":"ok","simulation":true}`
- Embedded amqtt broker bound `0.0.0.0:1883`; subscriber connected.
- `py -m simulation.runner` → 5 nodes publishing every 5 s.
- `GET /api/readings/latest` → live readings (age <5 s observed).
- `GET /api/devices` → all 5 nodes online.
- `GET /api/alerts` → real alerts generated (e.g. AIR-003 gas_proxy critical).
- `GET /api/analytics/stations`, `/api/citizen/summary`, `/api/circuit` → data.
- Frontend served at `/` with SPA fallback (`/live`, `/alerts` … → 200).
- Frontend build: esbuild-wasm bundle 823 kB + Tailwind CSS compiled.
- Screenshots: 15 real captures in `screenshots/` via `scripts/capture_screenshots.py`.

## Known issues / environment notes

- Native Node binaries blocked → esbuild-wasm used instead of Vite.
- Playwright bundled Chromium blocked → tests use `channel="msedge"`.
- SQLite used for verification; PostgreSQL path unverified (Docker daemon off).
- MQTT failure/recovery flags exercised via unit tests + command topic;
  `--inject-failures` available for manual resilience demos.
