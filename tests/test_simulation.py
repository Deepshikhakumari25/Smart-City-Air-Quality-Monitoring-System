"""Tests for virtual node payload generation."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.nodes import NODES, NODE_MAP
from simulation.virtual_esp32.node import VirtualNode


def test_five_nodes_defined():
    assert len(NODES) == 5
    assert {n["device_id"] for n in NODES} == \
        {"AIR-001", "AIR-002", "AIR-003", "AIR-004", "AIR-005"}


def test_payload_simulation_flag():
    node = VirtualNode(NODE_MAP["AIR-001"], seed=1)
    p = node.sample()
    assert p["simulation"] is True
    assert p["device_id"] == "AIR-001"
    assert p["type"] == "data"
    for key in ("mq135", "pms5003", "dht22", "co", "co2"):
        assert key in p


def test_scenarios_exist():
    from simulation.scenarios import SCENARIOS
    for name in ("clean_air", "moderate_pollution", "traffic_pollution",
                 "industrial_pollution", "dust_pollution", "sudden_spike"):
        assert name in SCENARIOS


def test_heartbeat_and_health():
    node = VirtualNode(NODE_MAP["AIR-002"], seed=2)
    hb = node.firmware.heartbeat(10.0)
    assert hb["simulation"] is True and hb["type"] == "heartbeat"
    h = node.health_report()
    assert h["simulation"] is True
    assert set(h["sensors"]) >= {"MQ135", "PMS5003", "DHT22"}


def test_node_recovery():
    node = VirtualNode(NODE_MAP["AIR-003"], seed=3)
    node.inject_failure()
    assert node.online is False
    node.recover()
    assert node.online is True
