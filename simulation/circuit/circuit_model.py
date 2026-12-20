"""Circuit model for the virtual enclosure: components, wiring, GPIO signals."""
from __future__ import annotations

from ..virtual_esp32.firmware import PIN_MAP

# Components placed inside the virtual enclosure
COMPONENTS = [
    {"id": "esp32", "name": "ESP32-WROOM-32", "type": "mcu",
     "x": 50, "y": 45, "w": 22, "h": 30,
     "description": "Main microcontroller (virtual)"},
    {"id": "mq135", "name": "MQ135 Gas Sensor", "type": "sensor",
     "x": 10, "y": 15, "w": 16, "h": 10,
     "description": "Analog gas/air-quality proxy (AO -> GPIO34)"},
    {"id": "pms5003", "name": "PMS5003 PM Sensor", "type": "sensor",
     "x": 10, "y": 75, "w": 16, "h": 12,
     "description": "UART particulate sensor (RX/TX -> GPIO16/17)"},
    {"id": "dht22", "name": "DHT22", "type": "sensor",
     "x": 82, "y": 15, "w": 14, "h": 10,
     "description": "Temp/humidity (DATA -> GPIO4, 4.7k pull-up)"},
    {"id": "rgb_led", "name": "RGB LED", "type": "actuator",
     "x": 82, "y": 55, "w": 12, "h": 12,
     "description": "Status indicator (GPIO25/26/27)"},
    {"id": "buzzer", "name": "Buzzer", "type": "actuator",
     "x": 82, "y": 78, "w": 12, "h": 8,
     "description": "Alert buzzer (GPIO18)"},
    {"id": "enclosure", "name": "Ventilated Enclosure", "type": "enclosure",
     "x": 5, "y": 5, "w": 90, "h": 90,
     "description": "IP-rated case with airflow vents and sun shield"},
]

# Wiring: (from_component, from_pin, to_component, to_pin, signal)
WIRES = [
    ("mq135", "AO", "esp32", "GPIO34", "analog_voltage"),
    ("mq135", "VCC", "esp32", "3V3", "power"),
    ("mq135", "GND", "esp32", "GND", "ground"),
    ("pms5003", "RX", "esp32", "GPIO16", "uart_rx"),
    ("pms5003", "TX", "esp32", "GPIO17", "uart_tx"),
    ("pms5003", "VCC", "esp32", "5V", "power"),
    ("pms5003", "GND", "esp32", "GND", "ground"),
    ("dht22", "DATA", "esp32", "GPIO4", "digital"),
    ("dht22", "VCC", "esp32", "3V3", "power"),
    ("dht22", "GND", "esp32", "GND", "ground"),
    ("rgb_led", "R", "esp32", "GPIO27", "pwm"),
    ("rgb_led", "Y", "esp32", "GPIO26", "pwm"),
    ("rgb_led", "G", "esp32", "GPIO25", "pwm"),
    ("rgb_led", "GND", "esp32", "GND", "ground"),
    ("buzzer", "SIG", "esp32", "GPIO18", "pwm"),
    ("buzzer", "GND", "esp32", "GND", "ground"),
]


def circuit_model() -> dict:
    """Return the full virtual circuit description for the frontend."""
    return {
        "simulation": True,
        "mcu": "ESP32-WROOM-32 (virtual)",
        "pin_map": PIN_MAP,
        "components": COMPONENTS,
        "wires": WIRES,
        "notes": [
            "All hardware is virtual - no physical measurements are taken.",
            "MQ135 AO is an analog proxy, not a certified pollutant sensor.",
            "PMS5003 communicates over UART2 at 9600 baud.",
        ],
    }


def enclosure_model() -> dict:
    """Virtual enclosure / mechanical layout model."""
    return {
        "simulation": True,
        "dimensions_mm": {"w": 120, "h": 80, "d": 45},
        "material": "UV-stabilised ABS (virtual)",
        "ip_rating": "IP65 (simulated)",
        "components": [
            {"name": "ESP32 module", "position": "center-rear", "x": 60, "y": 40},
            {"name": "MQ135", "position": "upper-left inlet zone", "x": 18, "y": 20},
            {"name": "PMS5003", "position": "lower-left inlet zone", "x": 18, "y": 65},
            {"name": "DHT22", "position": "upper-right, shaded", "x": 100, "y": 20},
            {"name": "RGB LED", "position": "front face, visible", "x": 110, "y": 45},
            {"name": "Buzzer", "position": "front face", "x": 110, "y": 65},
        ],
        "airflow": {
            "intake": "lower-left vent -> sensor chamber -> upper exhaust",
            "note": "Passive convection + simulated fan assist",
        },
        "maintenance": {
            "access_panel": "rear clip-on cover",
            "sensor_cleaning_interval_days": 30,
            "calibration_access": "MQ135 AO accessible via test pads TP1/TP2",
        },
        "sun_shield": "overhanging lip to reduce solar heating of sensors",
    }
