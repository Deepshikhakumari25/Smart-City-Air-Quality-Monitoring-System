"""Capture real simulator outputs for failure/recovery evidence."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.nodes import NODE_MAP
from simulation.virtual_esp32.node import VirtualNode

node = VirtualNode(NODE_MAP["AIR-005"], seed=99, sample_interval=2.0)

normal = node.sample()
node.inject_failure()
offline_payload = node.sample()
offline_health = node.health_report()
node.recover()
recovered = node.sample()
recovered_health = node.health_report()
logs = node.get_logs(20)

out = {
    "device_id": node.device_id,
    "sequence": [
        {"stage": "normal_sample", "payload": normal},
        {"stage": "after_inject_failure", "payload": offline_payload,
         "health": offline_health},
        {"stage": "after_recovery", "payload": recovered,
         "health": recovered_health},
    ],
    "firmware_logs": logs,
    "note": "Real output of simulation/virtual_esp32/node.py — simulated "
            "hardware behaviour, not physical measurements.",
}

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "screenshots", "simulation", "failure_evidence.json")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print("saved", path)
