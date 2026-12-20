"""Unit tests for the alert engine."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import alerts as A


def test_severity_levels():
    assert A.severity_for("pm2_5", 30) is None
    assert A.severity_for("pm2_5", 70) == "high"      # >= warn 60
    assert A.severity_for("pm2_5", 110) == "critical"  # >= crit 100
    assert A.severity_for("co2", 900) == "high"
    assert A.severity_for("co2", 1200) == "critical"


def test_moderate_band():
    # 85% of warn threshold -> moderate
    assert A.severity_for("pm2_5", 55) == "moderate"  # 60*0.85=51


def test_hysteresis_resolution():
    # resolves only below warn*(1-0.10)
    assert A.resolved_for("pm2_5", 50) is True    # < 54
    assert A.resolved_for("pm2_5", 58) is False   # still in hysteresis band


def test_evaluate_reading_nested():
    reading = {
        "pm2_5": 120, "pm10": 80, "co_ppm": 2.0, "co2_ppm": 500,
        "mq135": {"gas_proxy": 300.0, "available": True},
        "dht22": {"temperature_c": 25.0, "available": True},
    }
    events = A.evaluate_reading("AIR-001", reading)
    metrics = {e.metric for e in events}
    assert "pm2_5" in metrics          # 120 >= crit 100
    assert "gas_proxy" in metrics      # 300 >= crit 250
    # co2 500 < 800*0.85=680 -> not included
    assert "co2" not in metrics


def test_evaluate_reading_flat():
    reading = {"pm10": 200, "co_ppm": 12.0}
    events = A.evaluate_reading("AIR-002", reading)
    assert any(e.metric == "pm10" and e.severity == "critical" for e in events)
    assert any(e.metric == "co" and e.severity == "critical" for e in events)


def test_dedup_key():
    events = A.evaluate_reading("X", {"pm2_5": 200})
    assert all(e.dedup_key == "X:pm2_5" for e in events)
