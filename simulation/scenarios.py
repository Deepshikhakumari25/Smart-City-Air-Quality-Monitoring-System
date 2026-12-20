"""Pollution scenarios for the virtual city."""
from __future__ import annotations

import math


class Scenario:
    """A pollution scenario defines pollutant multipliers over time.

    Values are multipliers applied to each node's baseline pollutant levels.
    """

    def __init__(self, name: str, pm25_mult: float = 1.0, gas_mult: float = 1.0,
                 co_mult: float = 1.0, co2_mult: float = 1.0,
                 temp_offset: float = 0.0, description: str = ""):
        self.name = name
        self.pm25_mult = pm25_mult
        self.gas_mult = gas_mult
        self.co_mult = co_mult
        self.co2_mult = co2_mult
        self.temp_offset = temp_offset
        self.description = description

    def effective(self, t_seconds: float, spike: bool = False) -> dict:
        """Return pollutant multipliers at time t (seconds)."""
        if spike:
            burst = 4.0 * math.exp(-((t_seconds % 600.0) / 60.0) ** 2)
            return {
                "pm25_mult": self.pm25_mult + burst,
                "gas_mult": self.gas_mult + burst * 0.8,
                "co_mult": self.co_mult + burst * 0.5,
                "co2_mult": self.co2_mult + burst * 0.2,
                "temp_offset": self.temp_offset,
            }
        return {
            "pm25_mult": self.pm25_mult,
            "gas_mult": self.gas_mult,
            "co_mult": self.co_mult,
            "co2_mult": self.co2_mult,
            "temp_offset": self.temp_offset,
        }


SCENARIOS: dict[str, Scenario] = {
    "clean_air": Scenario(
        "clean_air", pm25_mult=0.5, gas_mult=0.5, co_mult=0.5, co2_mult=0.7,
        description="Clean air - low pollution baseline"),
    "moderate_pollution": Scenario(
        "moderate_pollution", pm25_mult=1.6, gas_mult=1.4, co_mult=1.3, co2_mult=1.2,
        description="Moderate city-wide pollution"),
    "traffic_pollution": Scenario(
        "traffic_pollution", pm25_mult=2.8, gas_mult=2.2, co_mult=3.0, co2_mult=2.0,
        temp_offset=1.5, description="Rush-hour traffic pollution spike"),
    "industrial_pollution": Scenario(
        "industrial_pollution", pm25_mult=3.5, gas_mult=3.2, co_mult=2.2, co2_mult=1.5,
        temp_offset=2.0, description="Industrial emissions event"),
    "dust_pollution": Scenario(
        "dust_pollution", pm25_mult=4.0, gas_mult=1.2, co_mult=1.0, co2_mult=0.9,
        description="Dust storm / construction dust event"),
    "sudden_spike": Scenario(
        "sudden_spike", pm25_mult=1.2, gas_mult=1.1, co_mult=1.1, co2_mult=1.1,
        description="Sudden pollution spike (recurring bursts)"),
}

# Per-node default scenarios for a realistic mixed city
NODE_SCENARIOS = {
    "AIR-001": "clean_air",            # Residential Zone
    "AIR-002": "industrial_pollution", # Industrial Zone
    "AIR-003": "traffic_pollution",    # Traffic Junction
    "AIR-004": "moderate_pollution",   # School Zone
    "AIR-005": "clean_air",            # Green Zone
}

# Per-node baselines (µg/m³ PM2.5, gas proxy units, CO ppm, CO2 ppm)
NODE_BASELINES = {
    "AIR-001": {"pm25": 18.0, "gas": 120.0, "co": 1.5, "co2": 450.0, "temp": 28.0},
    "AIR-002": {"pm25": 35.0, "gas": 260.0, "co": 4.0, "co2": 550.0, "temp": 31.0},
    "AIR-003": {"pm25": 30.0, "gas": 220.0, "co": 5.0, "co2": 700.0, "temp": 30.0},
    "AIR-004": {"pm25": 25.0, "gas": 150.0, "co": 2.5, "co2": 600.0, "temp": 29.0},
    "AIR-005": {"pm25": 12.0, "gas": 90.0, "co": 1.0, "co2": 420.0, "temp": 27.0},
}
