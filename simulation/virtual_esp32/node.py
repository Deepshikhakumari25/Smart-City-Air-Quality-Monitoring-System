"""A single virtual ESP32 node: sensors + firmware + scenario -> data payload."""
from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone

from ..scenarios import SCENARIOS, NODE_SCENARIOS, NODE_BASELINES
from .firmware import VirtualFirmware
from .sensors import MQ135Sensor, PMS5003Sensor, DHT22Sensor, COSensor, CO2Sensor


class VirtualNode:
    """Simulates one ESP32 air-quality monitoring node end to end."""

    def __init__(self, node_info: dict, seed: int = 42,
                 sample_interval: float = 5.0,
                 scenario_override: str | None = None):
        self.info = node_info
        self.device_id = node_info["device_id"]
        self.sample_interval = sample_interval
        self.scenario = SCENARIOS[scenario_override or NODE_SCENARIOS[self.device_id]]
        self.baseline = NODE_BASELINES[self.device_id]
        self._seed = seed
        self._start = time.time()

        # Sensors (seeded differently per node for independent streams)
        node_seed = seed + sum(ord(c) for c in self.device_id)
        self.mq135 = MQ135Sensor(seed=node_seed)
        self.pms5003 = PMS5003Sensor(seed=node_seed + 1)
        self.dht22 = DHT22Sensor(seed=node_seed + 2, base_temp=self.baseline["temp"])
        self.co = COSensor(seed=node_seed + 3, base_ppm=self.baseline["co"])
        self.co2 = CO2Sensor(seed=node_seed + 4, base_ppm=self.baseline["co2"])

        self.firmware = VirtualFirmware(
            self.device_id,
            log_callback=lambda m: self._logs.append(m))
        self._logs: list[str] = []

        # Runtime state
        self.online = True
        self.alert_level = "normal"
        self._last_publish = 0.0
        self._last_heartbeat = 0.0
        self._heartbeat_counter = 0
        self._failures_injected = 0
        self.firmware.boot()

    # ---------- core sampling ----------

    def _scenario_values(self) -> dict:
        t = time.time() - self._start
        spike = self.scenario.name == "sudden_spike"
        mult = self.scenario.effective(t, spike=spike)
        return {
            "pm25_base": self.baseline["pm25"] * mult["pm25_mult"],
            "gas": self.baseline["gas"] * mult["gas_mult"],
            "co": self.baseline["co"] * mult["co_mult"],
            "co2": self.baseline["co2"] * mult["co2_mult"],
            "temp_offset": mult["temp_offset"],
        }

    def sample(self) -> dict:
        """Produce one full sensor sample payload (simulation=True)."""
        if not self.online:
            return {"device_id": self.device_id, "simulation": True,
                    "online": False, "timestamp": time.time(),
                    "type": "data"}

        vals = self._scenario_values()
        mq = self.mq135.read(scenario_gas=vals["gas"], dt_seconds=self.sample_interval)
        pm = self.pms5003.read(pm25_base=vals["pm25_base"],
                               dt_seconds=self.sample_interval)
        th = self.dht22.read(dt_seconds=self.sample_interval,
                             temp_offset=vals["temp_offset"])
        co = self.co.read(scenario_co=max(0.0, vals["co"] - self.baseline["co"]),
                          dt_seconds=self.sample_interval)
        co2 = self.co2.read(scenario_co2=max(0.0, vals["co2"] - self.baseline["co2"]),
                            dt_seconds=self.sample_interval)

        # Overall availability: available only if core sensors returned data
        available = all(s.get("available", False)
                        for s in (mq, pm, th))

        payload = {
            "device_id": self.device_id,
            "name": self.info["name"],
            "zone": self.info["zone"],
            "latitude": self.info["latitude"],
            "longitude": self.info["longitude"],
            "type": "data",
            "simulation": True,
            "scenario": self.scenario.name,
            "available": available,
            "timestamp": time.time(),
            "iso_timestamp": datetime.now(timezone.utc).isoformat(),
            "sample_interval_s": self.sample_interval,
            "mq135": mq,
            "pms5003": pm,
            "dht22": th,
            "co": co,
            "co2": co2,
            "firmware": self.firmware.status_payload(),
            "message_id": str(uuid.uuid4()),
        }
        return payload

    # ---------- lifecycle ----------

    def maybe_heartbeat(self) -> dict | None:
        now = time.time()
        if now - self._last_heartbeat >= 30.0:
            self._last_heartbeat = now
            self._heartbeat_counter += 1
            hb = self.firmware.heartbeat(now - self._start,
                                         rssi_dbm=-45 - (self._heartbeat_counter % 5) * 3)
            hb.update({"name": self.info["name"], "zone": self.info["zone"],
                       "latitude": self.info["latitude"],
                       "longitude": self.info["longitude"],
                       "scenario": self.scenario.name,
                       "led_state": self.firmware.led_state,
                       "buzzer": self.firmware.buzzer_on})
            return hb
        return None

    def set_alert_level(self, level: str) -> None:
        if level != self.alert_level:
            self.firmware.set_leds(level)
            self.alert_level = level

    def inject_failure(self) -> str:
        """Simulate a random hardware failure for resilience testing."""
        import random as _r
        self._failures_injected += 1
        sensor = _r.choice([self.mq135, self.pms5003, self.dht22])
        sensor.failed = True
        self.online = False
        self.firmware._log(f"[FAULT] injected failure on {sensor.__class__.__name__}")
        return f"{self.device_id}:{sensor.__class__.__name__}"

    def recover(self) -> None:
        for s in (self.mq135, self.pms5003, self.dht22, self.co, self.co2):
            s.failed = False
        self.online = True
        self.firmware._log("[RECOVERY] node back online")

    def get_logs(self, n: int = 50) -> list[str]:
        return self._logs[-n:]

    def health_report(self) -> dict:
        return {
            "device_id": self.device_id,
            "online": self.online,
            "scenario": self.scenario.name,
            "uptime_s": round(time.time() - self._start, 1),
            "sensors": {
                "MQ135": self.mq135.health(),
                "PMS5003": self.pms5003.health(),
                "DHT22": self.dht22.health(),
                "CO_virtual": self.co.health(),
                "CO2_virtual": self.co2.health(),
            },
            "firmware": {
                "version": "virtual-esp32-firmware/1.0",
                "led_state": self.firmware.led_state,
                "buzzer": self.firmware.buzzer_on,
                "booted": self.firmware.booted,
            },
            "failures_injected": self._failures_injected,
            "simulation": True,
        }
