"""MQ135 gas sensor (AO pin) - air quality index proxy.

Produces raw ADC-style counts (0-4095), a derived gas proxy value and an
AQI-style proxy. This is NOT a certified pollutant measurement.
"""
from __future__ import annotations

import math
import random


class MQ135Sensor:
    """Simulated MQ135 analog gas sensor on GPIO34 (AO)."""

    def __init__(self, seed: int = 0, baseline: float = 320.0,
                 noise_sigma: float = 4.0, drift_per_hour: float = 1.5):
        self.rng = random.Random(seed)
        self.noise_sigma = noise_sigma
        self.drift_per_hour = drift_per_hour
        self.failed = False
        self._elapsed_hours = 0.0
        self._last_value: float | None = None
        self._missing_counter = 0

    def _true_value(self, scenario_gas: float) -> float:
        # scenario_gas is the absolute gas level for this scenario;
        # add slow drift + diurnal component on top
        drift = min(self.drift_per_hour * self._elapsed_hours, 30.0)
        diurnal = 6.0 * math.sin(2 * math.pi * (self._elapsed_hours % 24.0) / 24.0)
        return max(0.0, scenario_gas + drift + diurnal)

    def read(self, scenario_gas: float = 0.0, dt_seconds: float = 5.0) -> dict:
        """Return a simulated MQ135 sample."""
        self._elapsed_hours += dt_seconds / 3600.0
        if self.failed:
            return {"available": False, "reason": "sensor_failure", "simulation": True}
        # Occasional missing readings (~2%)
        if self.rng.random() < 0.02:
            self._missing_counter += 1
            return {"available": False, "reason": "missing_reading", "simulation": True}
        true_val = self._true_value(scenario_gas)
        noise = self.rng.gauss(0.0, self.noise_sigma)
        gas_proxy = max(0.0, round(true_val + noise, 1))
        # Map gas proxy (0-600) to ADC counts 0-4095
        adc = int(max(0, min(4095, gas_proxy / 600.0 * 4095)))
        aqi_proxy = int(max(0, min(500, gas_proxy * 0.9)))
        self._last_value = gas_proxy
        return {
            "available": True,
            "simulation": True,
            "pin": "GPIO34",
            "pin_name": "MQ135_AO",
            "raw_adc": adc,
            "gas_proxy": gas_proxy,
            "aqi_proxy": aqi_proxy,
            "unit": "ppb_proxy",
        }

    def health(self) -> dict:
        return {
            "sensor": "MQ135",
            "status": "failed" if self.failed else "ok",
            "last_value": self._last_value,
            "missing_readings": self._missing_counter,
            "simulation": True,
        }
