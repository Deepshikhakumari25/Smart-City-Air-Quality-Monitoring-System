"""MQTT subscriber: listens on airquality/+/data|status and feeds ingestion."""
from __future__ import annotations

import asyncio
import json
import logging
import os

import paho.mqtt.client as mqtt
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from .ingestion import ingest_data, ingest_status

logger = logging.getLogger("app.mqtt")


class MQTTSubscriber:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession],
                 host: str | None = None, port: int | None = None):
        self.session_factory = session_factory
        self.host = host or os.getenv("MQTT_HOST", "localhost")
        self.port = int(port or os.getenv("MQTT_PORT", "1883"))
        self.qos = int(os.getenv("MQTT_QOS", "1"))
        self._loop: asyncio.AbstractEventLoop | None = None
        self._queue: asyncio.Queue | None = None
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"airquality-backend-{os.getpid()}",
            clean_session=True,
        )
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self._connected = False

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        if reason_code == 0:
            self._connected = True
            prefix = os.getenv("MQTT_TOPIC_PREFIX", "airquality")
            client.subscribe(f"{prefix}/+/data", qos=self.qos)
            client.subscribe(f"{prefix}/+/status", qos=self.qos)
            client.subscribe(f"{prefix}/+/alerts", qos=self.qos)
            client.subscribe(f"{prefix}/+/commands", qos=self.qos)
            logger.info("MQTT subscriber connected to %s:%s", self.host, self.port)
        else:
            logger.warning("MQTT subscriber connect refused: %s", reason_code)

    def _on_message(self, client, userdata, msg) -> None:
        if self._queue is None or self._loop is None:
            return
        try:
            payload = json.loads(msg.payload.decode())
        except Exception as exc:
            logger.warning("Bad JSON on %s: %s", msg.topic, exc)
            return
        self._loop.call_soon_threadsafe(self._queue.put_nowait,
                                        (msg.topic, payload))

    async def start(self) -> None:
        self._loop = asyncio.get_running_loop()
        self._queue = asyncio.Queue()
        self.client.reconnect_delay_set(min_delay=1, max_delay=30)
        try:
            self.client.connect(self.host, self.port, keepalive=30)
        except Exception as exc:
            logger.warning("MQTT connect failed (%s); will retry", exc)
        self.client.loop_start()
        asyncio.create_task(self._consumer())

    async def _consumer(self) -> None:
        assert self._queue is not None
        while True:
            topic, payload = await self._queue.get()
            try:
                async with self.session_factory() as session:
                    if topic.endswith("/data"):
                        await ingest_data(session, payload)
                    elif topic.endswith("/status"):
                        await ingest_status(session, payload)
                    elif topic.endswith("/alerts"):
                        logger.info("Device alert message on %s", topic)
                    elif topic.endswith("/commands"):
                        logger.info("Device command message on %s: %s",
                                    topic, payload)
            except Exception:
                logger.exception("Failed to ingest message on %s", topic)

    async def stop(self) -> None:
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass
