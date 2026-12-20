# Calibration & Enclosure

## Calibration Center (`/api/calibration`, `/calibration` page)

- Records a **virtual calibration**: device, sensor (MQ135/PMS5003/DHT22),
  reference value (from a reference instrument), simulated value (auto-taken
  from the latest reading if omitted), computed `offset =
  reference − simulated`, before/after AQI fields, notes, timestamp.
- History table with before→after comparison and maintenance context.
- **Disclaimer**: these are offset estimates for maintenance planning —
  never a certified physical calibration.

## Virtual Enclosure (`/api/circuit/enclosure`, `/enclosure` page)

- 120×80×45 mm UV-stabilised ABS case (virtual), IP65 simulated rating.
- Component placement: ESP32 centre-rear; MQ135 & PMS5003 in the lower/upper
  inlet zone; DHT22 upper-right shaded; RGB LED + buzzer on the front face.
- Airflow: passive convection lower-left vents → sensor chamber → upper
  exhaust, optional simulated fan assist.
- Maintenance: rear clip-on panel, 30-day sensor cleaning interval,
  MQ135 AO access via TP1/TP2 test pads, sun-shield lip.
- Rendered as an SVG top-down view with vent positions, component labels
  and the convective airflow path.

## Drift handling in simulation

Sensor models accumulate slow drift (MQ135 drift_per_hour, capped) and
occasional missing readings, which is what calibration offsets are meant to
correct conceptually. Real deployments would apply offsets to raw counts
before conversion — here offsets are recorded for analysis only.
