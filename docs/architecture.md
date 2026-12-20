# System Architecture

## High-level design

```
┌────────────────────────── SIMULATION LAYER ──────────────────────────┐
│  simulation/runner.py                                               │
│   ├─ VirtualNode ×5 (AIR-001..005)                                   │
│   │    ├─ MQ135Sensor      (GPIO34 AO → ADC counts, gas proxy)       │
│   │    ├─ PMS5003Sensor    (UART GPIO16/17 → PM1/PM2.5/PM10)         │
│   │    ├─ DHT22Sensor      (GPIO4 → temp/humidity)                   │
│   │    ├─ COSensor/CO2Sensor (virtual channels)                      │
│   │    └─ VirtualFirmware  (pin map, ADC, UART frames, LEDs, buzzer) │
│   └─ MQTTPublisher (paho-mqtt, QoS 1, auto-reconnect)                │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ MQTT  airquality/{id}/{data,status,alerts,commands}
                                ▼
┌────────────────────────── MESSAGE BROKER ────────────────────────────┐
│  Eclipse Mosquitto (docker-compose)  OR  embedded amqtt broker       │
│  inside the backend process (EMBEDDED_MQTT_BROKER=1, default)        │
└───────────────────────────────┬──────────────────────────────────────┘
                                ▼
┌────────────────────────── BACKEND (FastAPI) ─────────────────────────┐
│  mqtt_subscriber → ingestion pipeline:                               │
│    validate (simulation=true required) → upsert device → compute    │
│    CPCB AQI estimate → persist Reading → evaluate alerts (hysteresis,│
│    dedup, cooldown) → broadcast via WebSocket hub                    │
│  Routers: devices, readings(+CSV), alerts, aqi, analytics,           │
│           calibration, citizen, circuit, ingest                      │
│  Services: aqi.py, alerts.py, analytics.py (pandas),                 │
│            forecasting.py (sklearn RF + IsolationForest)             │
│  Offline sweeper marks silent devices offline (>90 s).               │
└───────────────────────────────┬──────────────────────────────────────┘
                                ▼
┌────────────────────────── DATABASE ──────────────────────────────────┐
│  SQLite (dev)  or  PostgreSQL 16 (docker-compose)                    │
│  tables: devices, readings, alerts, calibrations                     │
└───────────────────────────────┬──────────────────────────────────────┘
                                ▼
┌────────────────────────── FRONTEND (React) ──────────────────────────┐
│  Built with esbuild-wasm + Tailwind v4; served by the backend at     │
│  http://localhost:8000 (SPA fallback). Live updates via /ws.         │
│  15 pages: overview, live, map, sensor details, AQI, trends,         │
│  forecast, anomalies, alerts, circuit, enclosure, calibration,       │
│  devices, citizen, settings.                                         │
└──────────────────────────────────────────────────────────────────────┘
```

## Design decisions

- **Zero-install local run**: embedded amqtt broker + SQLite mean the whole
  system runs with just Python and Node — no Docker required.
- **Single origin**: the backend serves `frontend/dist`, so REST, WebSocket
  and static assets share `http://localhost:8000` (no CORS pain).
- **Simulation honesty**: every payload is validated for `simulation: true`;
  AQI is always labelled an estimate; gas proxy is never treated as a
  certified pollutant.
- **Resilience**: MQTT reconnect with backoff, offline sweeper, sensor
  failure injection/recovery, alert hysteresis + dedup.
