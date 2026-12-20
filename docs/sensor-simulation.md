# Sensor Simulation

All sensors are software models producing **simulated** readings. Every
result dict contains `"simulation": true` and an `"available"` flag.

## MQ135 — `sensors/mq135.py` (GPIO34 AO)
- Raw 12-bit ADC counts (0–4095) derived from a gas-proxy level (0–600 scale).
- Adds Gaussian noise (σ≈4), slow sensor drift (capped at +30/hr) and a
  diurnal sinusoid.
- ~2% missing readings; `failed` flag returns `sensor_failure`.
- Output: `raw_adc`, `gas_proxy`, `aqi_proxy` — a proxy only, **not** a
  certified pollutant measurement.

## PMS5003 — `sensors/pms5003.py` (UART GPIO16/17)
- PM1.0, PM2.5, PM10 in µg/m³; PM10 ≥ PM2.5 by construction; PM1.0 ≈ 55–80%
  of PM2.5.
- Gaussian noise + optional scenario spike multiplier.
- ~1.5% missing readings; UART framing metadata (baud, pins).

## DHT22 — `sensors/dht22.py` (GPIO4)
- Temperature with diurnal cycle (±6 °C around base) + Gaussian noise.
- Humidity inversely correlated with temperature + noise, clamped 0–100%.

## Virtual CO / CO2 — `sensors/gas_models.py`
- CO (ppm) and CO2 (ppm) channels driven by scenario multipliers.
- CO₂ is explicitly **excluded** from official CPCB AQI.

## Common behaviours
- Configurable sampling interval (`--interval`, `SIM_PUBLISH_INTERVAL`).
- Per-node deterministic seeds → independent, reproducible streams.
- Device online/offline, heartbeat (30 s), health report per sensor
  (status, last value, missing-reading counter).
- `inject_failure()` randomly fails one sensor and marks node offline;
  `recover()` restores all.

## Node baselines (`simulation/scenarios.py`)

| Node | Zone | PM2.5 base | Gas base | CO base | CO₂ base |
|---|---|---|---|---|---|
| AIR-001 | Residential | 18 | 120 | 1.5 | 450 |
| AIR-002 | Industrial | 35 | 260 | 4.0 | 550 |
| AIR-003 | Traffic | 30 | 220 | 5.0 | 700 |
| AIR-004 | School | 25 | 150 | 2.5 | 600 |
| AIR-005 | Green | 12 | 90 | 1.0 | 420 |

Scenarios multiply these baselines; `sudden_spike` adds recurring Gaussian
bursts every ~10 min.
