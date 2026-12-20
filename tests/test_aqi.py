"""Unit tests for the CPCB AQI engine."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.aqi import (BREAKPOINTS, category_for, compute_aqi,
                             pollutant_sub_index)


def test_sub_index_boundaries_pm25():
    # CPCB PM2.5 breakpoints
    assert pollutant_sub_index("pm2_5", 0) == 0.0
    assert pollutant_sub_index("pm2_5", 30) == 50.0
    assert pollutant_sub_index("pm2_5", 60) == 100.0
    assert pollutant_sub_index("pm2_5", 90) == 200.0
    assert pollutant_sub_index("pm2_5", 120) == 300.0
    assert pollutant_sub_index("pm2_5", 250) == 400.0
    assert pollutant_sub_index("pm2_5", 500) == 500.0
    assert pollutant_sub_index("pm2_5", 999) == 500.0  # capped severe


def test_sub_index_interpolation():
    # midpoint of 31-60 band (51-100) -> ~75.5
    idx = pollutant_sub_index("pm2_5", 45)
    assert 70 < idx < 80


def test_sub_index_invalid():
    assert pollutant_sub_index("pm2_5", None) is None
    assert pollutant_sub_index("pm2_5", -5) is None
    assert pollutant_sub_index("nonexistent", 10) is None


def test_aqi_is_max_sub_index():
    res = compute_aqi(pm25=120, pm10=100, co_ppm=0.5)
    assert res["aqi"] == res["sub_indices"]["pm2_5"]
    assert res["dominant_pollutant"] == "pm2_5"
    assert res["label"] == "Simulated AQI Estimate"
    assert res["certified"] is False
    assert "CO2" not in str(res)


def test_aqi_missing_data():
    res = compute_aqi(pm25=None, pm10=None, co_ppm=None)
    assert res["aqi"] is None
    assert res["category"] == "No Data"


def test_aqi_partial_data():
    res = compute_aqi(pm25=20)  # only PM2.5
    assert res["aqi"] is not None
    assert res["sub_indices"]["pm2_5"] < 50


def test_category_for():
    assert category_for(10) == "Good"
    assert category_for(50) == "Good"
    assert category_for(51) == "Satisfactory"
    assert category_for(100) == "Satisfactory"
    assert category_for(101) == "Moderately Polluted"
    assert category_for(200) == "Moderately Polluted"
    assert category_for(201) == "Poor"
    assert category_for(300) == "Poor"
    assert category_for(301) == "Very Poor"
    assert category_for(400) == "Very Poor"
    assert category_for(401) == "Severe"
    assert category_for(500) == "Severe"


def test_co_ppm_conversion():
    # CO 1 ppm = 1.145 mg/m3 -> sits at top of first band boundary ~1.0-2.0
    idx = pollutant_sub_index("co", 1.0)
    assert idx is not None and 45 < idx < 60


def test_gas_proxy_excluded():
    # gas proxy is never part of official AQI sub-indices
    res = compute_aqi(pm25=10, pm10=20, co_ppm=1.0)
    assert set(res["sub_indices"].keys()) <= {"pm2_5", "pm10", "co"}
