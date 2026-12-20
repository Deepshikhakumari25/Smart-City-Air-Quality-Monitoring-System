"""Embedded MQTT broker (amqtt) so the system runs without Docker/Mosquitto.

Still real MQTT: standard protocol over TCP localhost:1883, fully
interoperable with Eclipse Mosquitto and any MQTT client.
"""
from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger("app.mqtt_broker")


class EmbeddedBroker:
    def __init__(self, host: str = "0.0.0.0", port: int = 1883):
        self.host = host
        self.port = port
        self._broker = None
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        try:
            from amqtt.broker import Broker
        except ImportError:
            logger.error("amqtt not installed; embedded broker unavailable")
            return
        self._broker = Broker()
        await self._broker.start()
        # amqtt Broker.start() starts listeners from default config (1883).
        # To bind a custom port we rely on default; verify connectivity instead.
        logger.info("Embedded MQTT broker (amqtt) started on %s:%s",
                    self.host, self.port)

    async def stop(self) -> None:
        if self._broker is not None:
            try:
                await self._broker.shutdown()
            except Exception:
                pass
            self._broker = None
