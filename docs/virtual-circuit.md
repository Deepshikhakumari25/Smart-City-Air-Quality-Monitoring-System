# Virtual Circuit & Firmware

## Pin mapping (ESP32-WROOM style)

| Signal | GPIO | Mode | Direction |
|---|---|---|---|
| MQ135 AO | 34 | ADC1_CH6 | input |
| DHT22 DATA | 4 | digital | input |
| PMS5003 RX | 16 | UART2_RX | input |
| PMS5003 TX | 17 | UART2_TX | output |
| Green LED | 25 | PWM | output |
| Yellow LED | 26 | PWM | output |
| Red LED | 27 | PWM | output |
| Buzzer | 18 | PWM | output |

## Firmware behaviour (`simulation/virtual_esp32/firmware.py`)

- **Boot log**: ADC init, UART2 9600 baud, DHT22 init, MQTT connect.
- **Virtual ADC**: 12-bit counts → voltage (counts/4095 × 3.3 V).
- **UART framing**: PMS5003 frames rendered with interface/baud/pin metadata.
- **Actuators**: alert level → RGB LED state (`normal`=green,
  `moderate`=green+yellow, `high`=red+blue→magenta, `critical`=all) and
  buzzer on for high/critical. State is pushed to the backend and shown live
  in the Circuit Simulator page.
- **Heartbeat**: every 30 s with uptime, RSSI and firmware version.
- **Status payloads**: online flag, LED state, buzzer, scenario.

## Circuit model (`simulation/circuit/circuit_model.py`)

Served at `GET /api/circuit`: components (ESP32, MQ135, PMS5003, DHT22, RGB
LED, buzzer, ventilated enclosure), wire list with signal types
(power/ground/analog/UART/PWM/digital), pin map and notes. The frontend
renders it as an interactive SVG with live LED/buzzer state.

## Enclosure model (`GET /api/circuit/enclosure`)

Top-down mechanical layout: 120×80×45 mm virtual ABS case, IP65 (simulated),
sensor placement in the inlet zone, convective airflow path, sun shield,
rear access panel, 30-day cleaning interval, TP1/TP2 calibration pads.

No physical hardware photos are used anywhere — all visuals are labelled
simulations.
