# Market Research (summary)

> Condensed research notes for the project report. Figures are indicative,
> not commissioned studies.

## Problem

Urban air pollution is a leading environmental health risk. Citizens lack
granular, real-time, zone-level air-quality information; municipalities
rely on sparse regulatory stations with hours-long latency.

## Market segments

1. **Municipal / smart-city programs** — city-wide sensor networks feeding
   command centres, public dashboards and emergency alerts. Buyers:
   municipal corporations, smart-city mission funds.
2. **Industrial & campus monitoring** — stacks, boundary fences, sensitive
   receptors (schools, hospitals). Buyers: industries, facility managers.
3. **Consumer / citizen apps** — hyperlocal AQI, activity guidance.
   Buyers: app users, insurers, wearables.
4. **Research & education** — low-cost IoT + ML teaching platforms.
   Buyers: universities, makers.

## Relevant standards & methods

- **CPCB National AQI** (India): 8 pollutants, breakpoint tables,
  sub-index interpolation — implemented here for the estimable subset.
- MQTT as the de-facto IoT telemetry transport; LoRaWAN/NB-IoT for wide-area
  nodes; reference-grade analyzers (e.g. BAM for PM, UV absorption for NO₂)
  for calibration.
- IEC 60751 / EPA equivalence methods for certified monitors; low-cost
  sensors (Plantower PMS series, Winsen MQ-series, Sensirion SCD) require
  field calibration against reference instruments.

## Gaps this prototype addresses

- End-to-end pipeline (sensor→MQTT→DB→AQI→alerts→dashboard) in one runnable
  package.
- Explicit simulation labelling and CPCB-honest AQI scoping.
- Virtual hardware/circuit views for design review without fabrication.

## Monetisation angles (future)

SaaS dashboards for municipalities, per-node hardware+subscription kits,
calibration-as-a-service, data APIs for insurers/research.
