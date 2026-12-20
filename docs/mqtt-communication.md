# MQTT Communication

## Broker

- **Local default**: embedded **amqtt** broker started inside the backend
  (`EMBEDDED_MQTT_BROKER=1`, default) listening on `localhost:1883` — real MQTT
  3.1.1, zero external dependencies.
- **Docker**: Eclipse Mosquitto via `docker-compose.yml` (ports 1883/9001,
  anonymous local access, persistence enabled).
- Set `EMBEDDED_MQTT_BROKER=0` + `MQTT_HOST`/`MQTT_PORT` to use an external broker.

## Topics

```
airquality/{device_id}/data       sensor payloads (every sample interval)
airquality/{device_id}/status     heartbeats & online/offline state
airquality/{device_id}/alerts     device-side alert notifications
airquality/{device_id}/commands   backend → device commands (recover, restart)
```

All messages are JSON. QoS configurable via `MQTT_QOS` (default 1).

## Publisher (`simulation/mqtt_client.py`)

- `paho-mqtt` v2 client, unique client-id per run, clean session.
- Auto-reconnect with backoff (`reconnect_delay_set`), publish confirmation
  via `wait_for_publish`, per-kind topic helpers, command subscription.

## Subscriber (`backend/app/mqtt_subscriber.py`)

- Subscribes to `airquality/+/data|status|alerts|commands`.
- paho callbacks marshal messages onto the asyncio loop → queue → consumer
  task → ingestion pipeline inside a DB session.
- Bad JSON is logged and dropped; ingestion errors are logged per message.

## Validation (`backend/app/ingestion.py`)

Required fields: `device_id`, `type`, `simulation`, `timestamp`.
`simulation` must be `true` — non-simulated payloads are rejected so fake
physical readings can never enter the system. Types handled: `data`,
`status`/`heartbeat`; `alerts`/`commands` are logged.

## Commands

`POST /api/devices/{id}/command?command=recover|restart` publishes a JSON
command to the device's commands topic; the simulation runner honours it.
