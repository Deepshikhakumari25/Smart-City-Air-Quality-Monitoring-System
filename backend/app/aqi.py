"""CPCB National Air Quality Index calculation.

Implements the CPCB methodology: pollutant-specific breakpoints,
sub-index interpolation, and AQI = highest valid sub-index.

IMPORTANT:
- CO2 is NOT part of the official CPCB AQI and is excluded here.
- The MQ135 gas proxy is NOT a certified pollutant and is excluded from the
  official sub-index set (kept separately as ``gas_proxy`` / ``aqi_proxy``).
- Because the full set of 8 CPCB pollutants is not measured, results are
  always labelled "Simulated AQI Estimate" - never a regulatory value.
"""
from __future__ import annotations

# CPCB breakpoints: (pollutant, unit, averaging, [(bp_low, bp_high, aqi_low, aqi_high)])
# Concentration breakpoints for 24-hour averages (SO2/NO2 as ppb handled upstream).
BREAKPOINTS = {
    "pm2_5": {
        "unit": "ug/m3", "avg": "24h",
        "bps": [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200),
                (91, 120, 201, 300), (121, 250, 301, 400), (250, 500, 401, 500)],
    },
    "pm10": {
        "unit": "ug/m3", "avg": "24h",
        "bps": [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200),
                (251, 350, 201, 300), (351, 430, 301, 400), (430, 510, 401, 500)],
    },
    "no2": {
        "unit": "ug/m3", "avg": "24h",
        "bps": [(0, 40, 0, 50), (41, 80, 51, 100), (81, 180, 101, 200),
                (181, 280, 201, 300), (281, 400, 301, 400), (400, 430, 401, 500)],
    },
    "so2": {
        "unit": "ug/m3", "avg": "24h",
        "bps": [(0, 40, 0, 50), (41, 80, 51, 100), (81, 180, 101, 200),
                (181, 280, 201, 300), (281, 400, 301, 400), (400, 430, 401, 500)],
    },
    "co": {
        "unit": "mg/m3", "avg": "24h",
        # ppm -> mg/m3 conversion: 1 ppm CO = 1.145 mg/m3 (25 C, 1 atm)
        "ppm_to_unit": 1.145,
        "bps": [(0, 1.0, 0, 50), (1.1, 2.0, 51, 100), (2.1, 4.0, 101, 200),
                (4.1, 8.0, 201, 300), (8.1, 10.0, 301, 400), (10.0, 20.0, 401, 500)],
    },
    "o3": {
        "unit": "ug/m3", "avg": "8h",
        "bps": [(0, 50, 0, 50), (51, 100, 51, 100), (101, 168, 101, 200),
                (169, 208, 201, 300), (209, 748, 301, 400), (749, 1200, 401, 500)],
    },
    "nh3": {
        "unit": "ug/m3", "avg": "24h",
        "bps": [(0, 200, 0, 50), (201, 400, 51, 100), (401, 800, 101, 200),
                (801, 1400, 201, 300), (1401, 2000, 301, 400), (2000, 2500, 401, 500)],
    },
}

# Pollutants we can actually estimate from the virtual sensor suite.
# CO2 and the MQ135 gas proxy are deliberately excluded from official AQI.
ESTIMABLE_POLLUTANTS = ("pm2_5", "pm10", "co")

CATEGORIES = [
    (50, "Good"),
    (100, "Satisfactory"),
    (200, "Moderately Polluted"),
    (300, "Poor"),
    (400, "Very Poor"),
    (500, "Severe"),
]


def _sub_index(concentration: float, bps: list[tuple[float, float, float, float]]) -> float | None:
    """Compute one pollutant sub-index per CPCB interpolation."""
    if concentration is None or concentration < 0:
        return None
    for bp_low, bp_high, aqi_low, aqi_high in bps:
        if concentration <= bp_high:
            if concentration <= bp_low and bp_low == 0:
                return float(aqi_low)
            span_bp = bp_high - bp_low
            span_aqi = aqi_high - aqi_low
            idx = ((aqi_high - aqi_low) / span_bp) * (concentration - bp_low) + aqi_low
            return round(max(0.0, min(500.0, idx)), 1)
    # Above highest breakpoint -> Severe (500)
    return 500.0


def pollutant_sub_index(pollutant: str, concentration: float) -> float | None:
    spec = BREAKPOINTS.get(pollutant)
    if spec is None or concentration is None:
        return None
    conv = spec.get("ppm_to_unit")
    if conv:
        concentration = concentration * conv
    return _sub_index(concentration, spec["bps"])


def category_for(aqi: float) -> str:
    for upper, name in CATEGORIES:
        if aqi <= upper:
            return name
    return "Severe"


def compute_aqi(pm25: float | None = None, pm10: float | None = None,
                co_ppm: float | None = None,
                extra: dict[str, float] | None = None) -> dict:
    """Compute a Simulated AQI Estimate from available pollutant readings.

    Returns dict with aqi, category, sub_indices and a disclaimer label.
    """
    values = {"pm2_5": pm25, "pm10": pm10, "co": co_ppm}
    if extra:
        values.update(extra)

    sub_indices: dict[str, float] = {}
    for pollutant in ESTIMABLE_POLLUTANTS:
        val = values.get(pollutant)
        if val is None:
            continue
        idx = pollutant_sub_index(pollutant, val)
        if idx is not None:
            sub_indices[pollutant] = idx

    if not sub_indices:
        return {
            "aqi": None,
            "category": "No Data",
            "label": "Simulated AQI Estimate",
            "sub_indices": {},
            "dominant_pollutant": None,
            "simulation": True,
            "certified": False,
            "note": "Insufficient valid pollutant data for AQI estimation",
        }

    dominant = max(sub_indices, key=sub_indices.get)
    aqi = sub_indices[dominant]
    return {
        "aqi": aqi,
        "category": category_for(aqi),
        "label": "Simulated AQI Estimate",
        "sub_indices": sub_indices,
        "dominant_pollutant": dominant,
        "simulation": True,
        "certified": False,
        "note": ("Estimated from PM2.5/PM10/CO only; full CPCB 8-pollutant "
                 "requirements not met. Not a regulatory measurement."),
    }
