# Database Design

## Engine

- **Dev default**: SQLite via `sqlite+aiosqlite` (`database/airquality.db`).
- **Production path**: PostgreSQL 16 via `postgresql+asyncpg` (docker-compose).
  Tables are created by `Base.metadata.create_all` at startup; use Alembic for
  managed migrations (`database/schema.sql` documents the logical schema).

## Tables

### devices
| column | type | notes |
|---|---|---|
| id | int PK | |
| device_id | str(32) unique idx | AIR-001…AIR-005 |
| name, zone | str | display metadata |
| latitude, longitude | float | map placement |
| description | text | |
| online | bool | updated by heartbeat/sweeper |
| last_seen | float epoch | offline if >90 s stale |
| firmware_version | str | virtual-esp32-firmware/1.0 |
| led_state | str(JSON) | RGB state from firmware |
| buzzer | bool | |
| scenario | str | active pollution scenario |
| created_at | float | |

### readings
| column | type | notes |
|---|---|---|
| id | int PK | |
| device_id | FK → devices.id | |
| device_code | str idx | denormalised for fast queries |
| timestamp | float idx | epoch seconds |
| iso_timestamp | str | UTC ISO |
| simulation | bool | always true (validated) |
| available | bool | core sensors returned data |
| pm1_0, pm2_5, pm10 | float | µg/m³ |
| temperature_c, humidity_pct | float | |
| gas_proxy, aqi_proxy | float | MQ135 proxies — not certified |
| co_ppm, co2_ppm | float | virtual channels |
| aqi, aqi_category, aqi_label | float/str | Simulated AQI Estimate |
| raw_json | text | full payload (truncated 60 kB) |

Indexes: `(device_code, timestamp)` composite + single-column indexes on
`device_code`, `timestamp`.

### alerts
id, device_id FK, device_code idx, metric, severity (moderate/high/critical),
value, threshold, message, status (active/acknowledged/resolved), dedup_key idx,
created_at idx, last_seen, resolved_at.

### calibrations
id, device_id FK, device_code idx, sensor, reference_value, simulated_value,
offset, before_aqi, after_aqi, notes, created_at.

## Relationships

`Device 1—* Reading`, `Device 1—* Alert`, `Device 1—* Calibration`
(cascade delete-orphan). Reads are time-series; retention/partitioning is a
future concern for PostgreSQL deployments.
