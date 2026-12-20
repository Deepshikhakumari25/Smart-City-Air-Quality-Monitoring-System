"""Virtual ESP32 firmware behaviour: pin map, ADC, UART framing, LEDs, buzzer,
heartbeat and firmware logs. Purely simulated - no real hardware."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

# Reference pin mapping (ESP32-WROOM style)
PIN_MAP = {
    "MQ135_AO": {"gpio": 34, "mode": "ADC1_CH6", "direction": "input"},
    "DHT22_DATA": {"gpio": 4, "mode": "digital", "direction": "input"},
    "PMS5003_RX": {"gpio": 16, "mode": "UART2_RX", "direction": "input"},
    "PMS5003_TX": {"gpio": 17, "mode": "UART2_TX", "direction": "output"},
    "LED_GREEN": {"gpio": 25, "mode": "PWM", "direction": "output"},
    "LED_YELLOW": {"gpio": 26, "mode": "PWM", "direction": "output"},
    "LED_RED": {"gpio": 27, "mode": "PWM", "direction": "output"},
    "BUZZER": {"gpio": 18, "mode": "PWM", "direction": "output"},
}


@dataclass
class VirtualFirmware:
    """Simulates ESP32 firmware execution for one node."""

    device_id: str
    log_callback: Callable[[str], None] | None = None
    led_state: dict = field(default_factory=lambda: {"green": 0, "yellow": 0, "red": 0})
    buzzer_on: bool = False
    booted: bool = False

    def boot(self) -> list[str]:
        logs = [
            f"[BOOT] {self.device_id} virtual ESP32 firmware starting",
            "[BOOT] Initialising virtual ADC (12-bit, GPIO34)",
            "[BOOT] Initialising UART2 9600 baud (GPIO16/17) for PMS5003",
            "[BOOT] Initialising DHT22 on GPIO4",
            "[BOOT] MQTT client connecting to broker",
            "[BOOT] Virtual firmware ready - all peripherals simulated",
        ]
        for line in logs:
            self._log(line)
        self.booted = True
        return logs

    def _log(self, msg: str) -> None:
        if self.log_callback:
            self.log_callback(msg)

    # ---- Virtual peripherals ----

    def adc_read(self, pin: str, raw_adc: int) -> dict:
        info = PIN_MAP[pin]
        voltage = round(raw_adc / 4095.0 * 3.3, 3)
        return {"pin": pin, "gpio": info["gpio"], "raw": raw_adc,
                "voltage_v": voltage, "mode": info["mode"], "simulation": True}

    def uart_frame(self, sensor: str, payload: dict) -> dict:
        """Represent a UART data frame for PMS5003."""
        return {
            "interface": "UART2",
            "rx_pin": "GPIO16", "tx_pin": "GPIO17",
            "baud": 9600,
            "sensor": sensor,
            "frame_hex": "".join(f"{b:02X}" for b in payload.get("_bytes", b"")),
            "payload": {k: v for k, v in payload.items() if k != "_bytes"},
            "simulation": True,
        }

    def set_leds(self, alert_level: str) -> dict:
        """RGB LED behaviour driven by alert level."""
        states = {"normal": (1, 0, 0), "moderate": (1, 1, 0),
                  "high": (1, 0, 1), "critical": (1, 1, 1)}
        g, y, r = states.get(alert_level, (1, 0, 0))
        self.led_state = {"green": g, "yellow": y, "red": r}
        self.buzzer_on = alert_level in ("high", "critical")
        self._log(f"[LED] alert_level={alert_level} RGB=({g},{y},{r}) "
                  f"buzzer={'ON' if self.buzzer_on else 'OFF'}")
        return {"led_state": dict(self.led_state), "buzzer": self.buzzer_on,
                "simulation": True}

    def heartbeat(self, uptime_s: float, rssi_dbm: float = -55.0) -> dict:
        return {
            "device_id": self.device_id,
            "type": "heartbeat",
            "uptime_s": round(uptime_s, 1),
            "rssi_dbm": rssi_dbm,
            "firmware": "virtual-esp32-firmware/1.0",
            "simulation": True,
            "timestamp": time.time(),
        }

    def status_payload(self, online: bool = True, extra: dict | None = None) -> dict:
        payload = {
            "device_id": self.device_id,
            "type": "status",
            "online": online,
            "simulation": True,
            "firmware": "virtual-esp32-firmware/1.0",
            "timestamp": time.time(),
        }
        if extra:
            payload.update(extra)
        return payload
