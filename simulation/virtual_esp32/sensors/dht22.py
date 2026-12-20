"""DHT22 temperature & humidity sensor (single-wire, GPIO4)."""
from __future__ import annotations

import math
import random


class DHT22Sensor:
    """Simulated DHT22 with diurnal temperature/humidity cycle."""

    def __init__(self, seed: int = 0, base_temp: float = 28.0,
                 noise_sigma: float = 0.4):
        self.rng = random.Random(seed)
        self.base_temp = base_temp
        self.noise_sigma = noise_sigma
        self.failed = False
        self._t_hours = 0.0
        self._last: dict | None = None
        self._missing_counter = 0

    def read(self, dt_seconds: float = 5.0, temp_offset: float = 0.0) -> dict:
        self._t_hours += dt_seconds / 3600.0
        if self.failed:
            return {"available": False, "reason": "sensor_failure", "simulation": True}
        if self.rng.random() < 0.01:
            self._missing_counter += 1
            return {"available": False, "reason": "missing_reading", "simulation": True}

        # Diurnal cycle: peak ~14:00
        hour_frac = (self._t_hours % 24.0) / 24.0
        diurnal = 6.0 * math.sin(2 * math.pi * (hour_frac - 0.33))
        temp = self.base_temp + temp_offset + diurnal + self.rng.gauss(0, self.noise_sigma)
        humidity = 65.0 - diurnal * 1.5 + self.rng.gauss(0, 1.5)
        result = {
            "available": True,
            "simulation": True,
            "pin": "GPIO4",
            "pin_name": "DHT22_DATA",
            "temperature_c": round(temp, 1),
            "humidity_pct": round(max(0.0, min(100.0, humidity)), 1),
        }
        self._last = result
        return result

    def health(self) -> dict:
        return {
            "sensor": "DHT22",
            "status": "failed" if self.failed else "ok",
            "last_value": self._last,
            "missing_readings": self._missing_counter,
            "simulation": True,
        }
