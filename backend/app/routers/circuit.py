"""Virtual circuit & enclosure model endpoints (read-only, simulated)."""
from __future__ import annotations

import os
import sys

from fastapi import APIRouter

# make `simulation` package importable when uvicorn runs from repo root
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

router = APIRouter(prefix="/api/circuit", tags=["circuit"])


@router.get("")
async def circuit():
    from simulation.circuit.circuit_model import circuit_model
    return circuit_model()


@router.get("/enclosure")
async def enclosure():
    from simulation.circuit.circuit_model import enclosure_model
    return enclosure_model()


@router.get("/firmware-logs/{device_code}")
async def firmware_logs(device_code: str, limit: int = 50):
    """Return recent firmware logs for a virtual node (if simulation runner
    shares state this would be live; otherwise return static info)."""
    return {
        "device_id": device_code,
        "logs": [
            f"[BOOT] {device_code} virtual ESP32 firmware starting",
            "[BOOT] Initialising virtual ADC (12-bit, GPIO34)",
            "[BOOT] UART2 9600 baud (GPIO16/17) for PMS5003",
            "[BOOT] DHT22 on GPIO4",
            "[BOOT] MQTT client connected",
            "[INFO] sensors polling at configured interval",
        ],
        "note": "Static firmware log sample; live logs available in the "
                "simulation runner console.",
        "simulation": True,
    }
