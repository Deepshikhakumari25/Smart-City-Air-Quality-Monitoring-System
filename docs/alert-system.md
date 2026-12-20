# Alert System

Implementation: `backend/app/alerts.py` + integration in
`backend/app/ingestion.py`.

## Thresholds (demonstration values — NOT universal health standards)

| Metric | Moderate ≥85% warn | High ≥warn | Critical ≥crit | Unit |
|---|---|---|---|---|
| PM2.5 | 51 | 60 | 100 | µg/m³ |
| PM10 | 85 | 100 | 150 | µg/m³ |
| CO₂ | 680 | 800 | 1000 | ppm |
| CO | 3.4 | 4 | 9 | ppm |
| Gas proxy | 127.5 | 150 | 250 | proxy |
| Temperature | 29.75 | 35 | 40 | °C |

All configurable via `ALERT_*` environment variables.

## Lifecycle

1. **Detection** — each ingested reading is evaluated per metric.
2. **Dedup** — one active alert per `device:metric`; repeats update
   `last_seen`/`value` instead of duplicating.
3. **Escalation** — severity upgrades to `critical` when the crit threshold
   is crossed (broadcast over WebSocket).
4. **Hysteresis** — an alert resolves only when the metric falls below
   `warn × 0.90`.
5. **Cooldown** — `COOLDOWN_S = 300` constant reserved for repeat-alert
   throttling (dedup key prevents spam meanwhile).
6. **Acknowledgement / resolution** — REST endpoints update status;
   `resolved_at` recorded.
7. **Offline alerts** — the offline sweeper marks devices offline after
   90 s of silence and broadcasts status (frontend shows Offline badge).

## Actuators (virtual)

Alert level drives the simulated RGB LED (GPIO25/26/27) and buzzer
(GPIO18): normal→green, moderate→green+yellow, high→red+magenta,
critical→all + buzzer. State is stored on the device and rendered live in
the Circuit Simulator and Device Management pages.

## History & API

`GET /api/alerts?status=&device_code=`, `GET /api/alerts/summary`,
`POST /api/alerts/{id}/acknowledge|resolve`. The Alert Center page provides
filters, severity badges and actions.

## No external services

The system works fully offline — no SMS/email/webhook dependencies.
