"""Virtual ESP32 device registry: five independent nodes."""
from __future__ import annotations

NODES = [
    {
        "device_id": "AIR-001",
        "name": "Residential Zone",
        "zone": "residential",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "description": "Dense residential locality monitoring node",
    },
    {
        "device_id": "AIR-002",
        "name": "Industrial Zone",
        "zone": "industrial",
        "latitude": 28.6358,
        "longitude": 77.2245,
        "description": "Industrial estate with stack emissions",
    },
    {
        "device_id": "AIR-003",
        "name": "Traffic Junction",
        "zone": "traffic",
        "latitude": 28.6315,
        "longitude": 77.2167,
        "description": "Major signalized junction with heavy vehicular load",
    },
    {
        "device_id": "AIR-004",
        "name": "School Zone",
        "zone": "school",
        "latitude": 28.6080,
        "longitude": 77.2010,
        "description": "School campus sensitive-receptor node",
    },
    {
        "device_id": "AIR-005",
        "name": "Green Zone",
        "zone": "green",
        "latitude": 28.6200,
        "longitude": 77.1900,
        "description": "Urban park / green cover reference node",
    },
]

NODE_MAP = {n["device_id"]: n for n in NODES}
