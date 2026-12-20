"""Virtual CO and CO2 gas models (not dedicated hardware in the base build;
simulated as derived channels for analytics/alerting)."""
from __future__ import annotations

import random


class COSensor:
    """Simulated carbon-monoxide channel (ppm)."""

    def __init__(self, seed: int = 0, base_ppm: float = 2.0,
                 noise_sigma: float = 0.4):
        self.rng = random.Random(seed)
        self.base_ppm = base_ppm
        self.noise_sigma = noise_sigma
        self.failed = False
        self._last: float | None = None
        self._missing_counter = 0

    def read(self, scenario_co: float = 0.0, dt_seconds: float = 5.0) -> dict:
        if self.failed:
            return {"available": False, "reason": "sensor_failure", "simulation": True}
        if self.rng.random() < 0.01:
            self._missing_counter += 1
            return {"available": False, "reason": "missing_reading", "simulation": True}
        value = max(0.0, round(self.base_ppm + scenario_co
                               + self.rng.gauss(0, self.noise_sigma), 1))
        self._last = value
        return {"available": True, "simulation": True,
                "co_ppm": value, "unit": "ppm", "channel": "virtual_co"}

    def health(self) -> dict:
        return {"sensor": "CO_virtual", "status": "failed" if self.failed else "ok",
                "last_value": self._last, "missing_readings": self._missing_counter,
                "simulation": True}


class CO2Sensor:
    """Simulated carbon-dioxide channel (ppm). NOT part of official CPCB AQI."""

    def __init__(self, seed: int = 0, base_ppm: float = 420.0,
                 noise_sigma: float = 25.0):
        self.rng = random.Random(seed)
        self.base_ppm = base_ppm
        self.noise_sigma = noise_sigma
        self.failed = False
        self._last: float | None = None
        self._missing_counter = 0

    def read(self, scenario_co2: float = 0.0, dt_seconds: float = 5.0) -> dict:
        if self.failed:
            return {"available": False, "reason": "sensor_failure", "simulation": True}
        if self.rng.random() < 0.01:
            self._missing_counter += 1
            return {"available": False, "reason": "missing_reading", "simulation": True}
        value = max(0.0, round(self.base_ppm + scenario_co2
                               + self.rng.gauss(0, self.noise_sigma), 0))
        self._last = value
        return {"available": True, "simulation": True,
                "co2_ppm": value, "unit": "ppm", "channel": "virtual_co2"}

    def health(self) -> dict:
        return {"sensor": "CO2_virtual", "status": "failed" if self.failed else "ok",
                "last_value": self._last, "missing_readings": self._missing_counter,
                "simulation": True}
