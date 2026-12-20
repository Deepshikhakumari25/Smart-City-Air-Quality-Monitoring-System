# AQI Methodology (CPCB)

Implementation: `backend/app/aqi.py`.

## Method

1. **Pollutant sub-indices** — for each pollutant with a valid reading, the
   CPCB breakpoint table maps concentration → 0–500 sub-index via linear
   interpolation:

   `sub_index = ((AQI_hi − AQI_lo)/(BP_hi − BP_lo)) × (C − BP_lo) + AQI_lo`

   clipped to [0, 500]; concentrations above the top breakpoint → 500 (Severe).

2. **AQI = highest valid sub-index** across available pollutants.

3. **Categories**: 0–50 Good · 51–100 Satisfactory · 101–200 Moderately
   Polluted · 201–300 Poor · 301–400 Very Poor · 401–500 Severe.

## Breakpoints used (24-h averages unless noted)

| Pollutant | Unit | Bands (concentration → AQI) |
|---|---|---|
| PM2.5 | µg/m³ | 0–30→0-50, 31–60→51-100, 61–90→101-200, 91–120→201-300, 121–250→301-400, 250+→401-500 |
| PM10 | µg/m³ | 0–50, 51–100, 101–250, 251–350, 351–430, 430+ (same AQI bands) |
| CO | mg/m³ | 0–1, 1.1–2, 2.1–4, 4.1–8, 8.1–10, 10+ (ppm converted ×1.145) |
| NO₂/SO₂/O₃/NH₃ | — | defined in `BREAKPOINTS` for completeness; not estimable from current sensors |

## Scope limits (important)

- **Estimable pollutants**: PM2.5, PM10, CO only. The official CPCB AQI
  requires 8 pollutants; therefore every result is labelled
  **"Simulated AQI Estimate"** (`label`, `certified: false`).
- **CO₂ is excluded** — it is not a CPCB AQI pollutant.
- **MQ135 gas proxy is excluded** — it is an analog proxy, not a certified
  pollutant measurement. It is displayed separately (`gas_proxy`,
  `aqi_proxy`) and used only for alerting.
- **Missing data**: pollutants with `None`/negative values are skipped;
  if none remain, AQI = `No Data`.
- Unit validation is enforced via per-pollutant `unit`/`ppm_to_unit` spec.

## Tests

`tests/test_aqi.py` covers breakpoint boundaries, interpolation, invalid
input, missing/partial data, category boundaries, CO ppm→mg/m³ conversion
and exclusion of the gas proxy (38 tests total, all passing).
