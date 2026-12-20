"""PMS5003 particulate matter sensor (UART on GPIO16/17)."""
from __future__ import annotations

import random


class PMS5003Sensor:
    """Simulated PMS5003 laser particle sensor reporting PM1/PM2.5/PM10."""

    def __init__(self, seed: int = 0, noise_sigma: float = 1.5,
                 spike_chance: float = 0.0):
        self.rng = random.Random(seed)
        self.noise_sigma = noise_sigma
        self.spike_chance = spike_chance   # scenarios may raise this
        self.failed = False
        self._last: dict | None = None
        self._missing_counter = 0

    def read(self, pm25_base: float = 20.0, pm10_ratio: float = 1.8,
             dt_seconds: float = 5.0) -> dict:
        if self.failed:
            return {"available": False, "reason": "sensor_failure", "simulation": True}
        if self.rng.random() < 0.015:
            self._missing_counter += 1
            return {"available": False, "reason": "missing_reading", "simulation": True}

        spike = 0.0
        if self.rng.random() < self.spike_chance:
            spike = self.rng.uniform(30.0, 120.0)

        noise25 = abs(self.rng.gauss(0.0, self.noise_sigma))
        pm25 = max(0.0, round(pm25_base + noise25 + spike, 1))
        pm10 = max(pm25, round(pm25 * pm10_ratio + abs(self.rng.gauss(0, 3.0)), 1))
        pm1 = max(0.0, round(pm25 * self.rng.uniform(0.55, 0.8), 1))
        result = {
            "available": True,
            "simulation": True,
            "interface": "UART",
            "rx_pin": "GPIO16",
            "tx_pin": "GPIO17",
            "pm1_0": pm1,
            "pm2_5": pm25,
            "pm10": pm10,
            "unit": "ug/m3",
        }
        self._last = result
        return result

    def health(self) -> dict:
        return {
            "sensor": "PMS5003",
            "status": "failed" if self.failed else "ok",
            "last_value": self._last,
            "missing_readings": self._missing_counter,
            "simulation": True,
        }
