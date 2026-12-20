"""MQTT publisher used by the simulation runner.

Publishes JSON payloads to airquality/{device_id}/{data|status|alerts|commands}.
Supports automatic reconnection and QoS configuration.
"""
from __future__ import annotations

import json
import logging
import os
import time

import paho.mqtt.client as mqtt

logger = logging.getLogger("sim.mqtt")

TOPIC_PREFIX = "airquality"


def topics_for(device_id: str) -> dict[str, str]:
    return {
        "data": f"{TOPIC_PREFIX}/{device_id}/data",
        "status": f"{TOPIC_PREFIX}/{device_id}/status",
        "alerts": f"{TOPIC_PREFIX}/{device_id}/alerts",
        "commands": f"{TOPIC_PREFIX}/{device_id}/commands",
    }


class MQTTPublisher:
    def __init__(self, host: str | None = None, port: int | None = None,
                 qos: int | None = None, client_id: str = "sim-publisher"):
        self.host = host or os.getenv("MQTT_HOST", "localhost")
        self.port = int(port or os.getenv("MQTT_PORT", "1883"))
        self.qos = int(qos if qos is not None else os.getenv("MQTT_QOS", "1"))
        self.username = os.getenv("MQTT_USERNAME") or None
        self.password = os.getenv("MQTT_PASSWORD") or None
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"{client_id}-{int(time.time())}",
            clean_session=True,
        )
        if self.username:
            self.client.username_pw_set(self.username, self.password)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self._connected = False
        self._connect()

    def _connect(self) -> None:
        try:
            self.client.connect(self.host, self.port, keepalive=30)
            self.client.loop_start()
        except Exception as exc:  # broker may not be up yet; loop_start retries via reconnect
            logger.warning("MQTT connect failed (%s); will retry", exc)
            self.client.reconnect_delay_set(min_delay=1, max_delay=30)
            try:
                self.client.loop_start()
            except Exception:
                pass

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        if reason_code == 0:
            self._connected = True
            logger.info("MQTT connected to %s:%s", self.host, self.port)
        else:
            logger.warning("MQTT connect refused: %s", reason_code)

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        self._connected = False
        logger.warning("MQTT disconnected (rc=%s); reconnecting", reason_code)

    def publish(self, device_id: str, kind: str, payload: dict) -> bool:
        """kind in {'data','status','alerts','commands'}"""
        topic = topics_for(device_id)[kind]
        try:
            info = self.client.publish(topic, json.dumps(payload), qos=self.qos)
            info.wait_for_publish(timeout=5)
            return info.rc == mqtt.MQTT_ERR_SUCCESS
        except Exception as exc:
            logger.error("publish failed on %s: %s", topic, exc)
            return False

    def publish_data(self, device_id: str, payload: dict) -> bool:
        return self.publish(device_id, "data", payload)

    def publish_status(self, device_id: str, payload: dict) -> bool:
        return self.publish(device_id, "status", payload)

    def publish_alerts(self, device_id: str, payload: dict) -> bool:
        return self.publish(device_id, "alerts", payload)

    def subscribe_commands(self, device_id: str, callback) -> None:
        topic = topics_for(device_id)["commands"]
        self.client.subscribe(topic, qos=self.qos)
        self.client.on_message = lambda c, u, msg: callback(
            device_id, msg.topic, json.loads(msg.payload.decode()))

    def close(self) -> None:
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass
