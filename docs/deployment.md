# Deployment

## Local development (zero-install)

```powershell
py -m pip install -r requirements.txt
npm --prefix frontend install
npm --prefix frontend run build
scripts\start_all.bat        # or run the two commands manually
```

Backend serves API + built frontend + embedded MQTT broker on
`http://localhost:8000`. Simulator runs as a separate process.

## Docker mode (Mosquitto + PostgreSQL)

```powershell
docker compose up -d
```

`.env`:

```
EMBEDDED_MQTT_BROKER=0
MQTT_HOST=localhost
MQTT_PORT=1883
DATABASE_URL=postgresql+asyncpg://airquality:airquality@localhost:5432/airquality
```

`docker-compose.yml` provides:
- `mosquitto` — Eclipse Mosquitto 2 on 1883/9001 (config: `database/mosquitto.conf`)
- `postgres` — PostgreSQL 16 Alpine on 5432 (db/user/pass: airquality)

For PostgreSQL, run Alembic migrations or let `create_all` bootstrap the
schema on first start (fine for dev; add Alembic for production).

## Environment variables

See `.env.example`: MQTT host/port/QoS/credentials, `DATABASE_URL`,
`BACKEND_HOST/PORT`, `CORS_ORIGINS`, `SIM_*`, `ALERT_*` thresholds.

## Production notes

- Put a real MQTT broker (Mosquitto with ACLs/TLS) in front; disable the
  embedded broker.
- Use PostgreSQL + connection pooling; consider TimescaleDB for the
  `readings` time series.
- Serve the frontend via the same FastAPI app or a CDN/nginx; the SPA
  fallback route handles client-side routes.
- Add authentication/authorisation before exposing beyond localhost —
  none is implemented in this prototype.
- Train/persist ML models offline (`py -m ml.train_model`) and ship
  `ml/models/*.pkl` with the deployment.
