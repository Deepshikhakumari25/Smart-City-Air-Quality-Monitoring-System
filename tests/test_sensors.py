"""Unit tests for virtual sensor models."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.virtual_esp32.sensors import (COSensor, CO2Sensor, DHT22Sensor,
                                              MQ135Sensor, PMS5003Sensor)


def test_mq135_fields():
    s = MQ135Sensor(seed=1)
    r = s.read(scenario_gas=100.0)
    assert r["simulation"] is True
    assert r["available"] is True
    assert 0 <= r["raw_adc"] <= 4095
    assert r["gas_proxy"] > 0


def test_pms5003_fields():
    s = PMS5003Sensor(seed=2)
    r = s.read(pm25_base=30.0)
    assert r["simulation"] is True
    assert r["pm2_5"] >= 0 and r["pm10"] >= r["pm2_5"]
    assert r["rx_pin"] == "GPIO16" and r["tx_pin"] == "GPIO17"


def test_dht22_ranges():
    s = DHT22Sensor(seed=3)
    r = s.read()
    assert -20 < r["temperature_c"] < 60
    assert 0 <= r["humidity_pct"] <= 100


def test_co_co2_models():
    co = COSensor(seed=4).read(scenario_co=2.0)
    co2 = CO2Sensor(seed=5).read(scenario_co2=300.0)
    assert co["co_ppm"] > 0 and co2["co2_ppm"] > 0
    assert co["simulation"] and co2["simulation"]


def test_sensor_failure():
    s = MQ135Sensor(seed=6)
    s.failed = True
    r = s.read(scenario_gas=50)
    assert r["available"] is False
    assert r["reason"] == "sensor_failure"


def test_deterministic_seed():
    a = PMS5003Sensor(seed=7).read(pm25_base=20)
    b = PMS5003Sensor(seed=7).read(pm25_base=20)
    assert a["pm2_5"] == b["pm2_5"]
