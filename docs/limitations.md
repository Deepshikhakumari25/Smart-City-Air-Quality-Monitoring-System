# Limitations

## Simulation limits
- All readings are synthetic models — they reproduce *plausible* behaviour
  (noise, drift, diurnal cycles, scenario multipliers, spikes, failures)
  but are not physical measurements.
- Virtual CO and CO₂ channels are derived quantities, not sensor hardware.
- Sensor "failure" is a boolean flag; real failure modes (bias, flooding,
  condensation, insect ingress) are only approximated.

## AQI limits
- Only PM2.5, PM10 and CO sub-indices are computed. The official CPCB AQI
  requires eight pollutants (PM2.5, PM10, NO₂, SO₂, CO, O₃, NH₃, lead) —
  therefore every value is a **Simulated AQI Estimate**, never a regulatory
  measurement.
- Averaging-period validation is modelled conceptually; the system works on
  instantaneous samples rather than certified 24-h/8-h means.
- The MQ135 gas proxy and virtual CO₂ are excluded from official AQI.

## Calibration limits
- Calibration records store offsets for maintenance planning; nothing is
  applied to raw readings and nothing is certified.

## Platform limits
- SQLite is the default DB (zero-install). Concurrent write throughput and
  long-term retention would need PostgreSQL/TimescaleDB.
- The embedded amqtt broker is a development convenience, not a hardened
  broker (no TLS/ACLs/user management).
- No authentication or authorisation — do not expose beyond localhost.
- No external notifications (SMS/email/webhooks) — alert state is internal.

## ML limits
- Models train on simulated data; forecasts are indicative. Feature set is
  small; no temporal deep-learning models (intentionally, to keep the
  project lightweight).

## Environment limits (this machine)
- Windows Application Control blocks native `.node`/`.exe` binaries:
  Vite/Rollup and Playwright's bundled Chromium cannot run. The frontend
  therefore builds with **esbuild-wasm**, and Playwright tests use the
  installed signed Edge/Chrome channel.
- Docker Desktop daemon was not running during verification; the
  docker-compose path is provided but was verified only at config level.
