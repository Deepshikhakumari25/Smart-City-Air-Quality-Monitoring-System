# System Design

## Components

### Virtual node (`simulation/virtual_esp32/node.py`)
Each `VirtualNode` owns five sensor models, a `VirtualFirmware`, a scenario and
a baseline pollutant profile. `sample()` produces the full JSON payload
published to MQTT; `maybe_heartbeat()` emits a 30 s heartbeat;
`inject_failure()`/`recover()` exercise resilience paths.

### Firmware model (`simulation/virtual_esp32/firmware.py`)
- Pin map: MQ135 AO→GPIO34 (ADC1_CH6), DHT22→GPIO4, PMS5003 RX/TX→GPIO16/17
  (UART2 @9600), RGB LED→GPIO25/26/27 (PWM), Buzzer→GPIO18.
- `adc_read()` converts 12-bit counts to voltage; `uart_frame()` renders UART
  telemetry; `set_leds()` maps alert level → RGB state + buzzer;
  `heartbeat()`/`status_payload()` produce device telemetry.

### Ingestion (`backend/app/ingestion.py`)
Validates payloads (requires `simulation: true`), upserts the device,
flattens nested sensor readings, computes the Simulated AQI Estimate,
persists a `Reading`, evaluates alerts, commits, then broadcasts a compact
reading over the WebSocket hub.

### Alert engine (`backend/app/alerts.py`)
- Thresholds (demo values, env-configurable): PM2.5 60/100, PM10 100/150,
  CO₂ 800/1000, CO 4/9, gas proxy 150/250, temp 35/40 °C.
- Severity: moderate (≥85% of warn), high (≥warn), critical (≥crit).
- Hysteresis: resolve only below warn×(1−10%).
- Dedup via `dedup_key = device:metric`; active alerts update `last_seen`/value
  and escalate to critical; resolved alerts get `resolved_at`.

### Analytics (`backend/app/analytics.py`)
pandas-based daily/weekly/monthly aggregates, station comparison and an
hour×weekday PM2.5 heatmap over stored readings.

### Forecasting (`backend/app/forecasting.py`)
RandomForestRegressor for PM2.5/PM10 (features: other pollutants, temp,
humidity, gas, CO, CO₂, hour, dow) with a chronological 80/20 split reporting
MAE/RMSE; IsolationForest (contamination 0.05) for anomalies. Models persist
to `ml/models/*.pkl` via joblib.

## Data flow (one reading)

1. Node samples sensors → payload (`simulation: true`, `type: "data"`).
2. Publisher sends to `airquality/{id}/data` (QoS 1).
3. Subscriber validates → ingestion → DB row + AQI + alert evaluation.
4. WebSocket broadcast → dashboards update live.
5. Offline sweeper flips `online=false` after 90 s of silence.
