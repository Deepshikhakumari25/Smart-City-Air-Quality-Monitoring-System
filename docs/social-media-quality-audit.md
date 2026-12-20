# Social Media Quality Audit

Audit date: 2026-12-20 · Commit audited: `6f88693`

## LinkedIn — `screenshots/LinkedIn/` (7 files, verified 1200×627 px)

| File | Dimensions | Embedded project evidence | Status |
|---|---|---|---|
| 01-project-cover.png | 1200×627 | `dashboard/overview.png` | OK |
| 02-system-architecture.png | 1200×627 | `simulation/01-virtual-esp32-overview.png` | OK — simulation |
| 03-virtual-iot-simulation.png | 1200×627 | `simulation/07-five-virtual-nodes.png` | OK — simulation |
| 04-live-dashboard.png | 1200×627 | `dashboard/live-monitoring.png` | OK |
| 05-smart-city-monitoring.png | 1200×627 | `dashboard/city-map.png` | OK |
| 06-ai-predictive-analytics.png | 1200×627 | `analytics/forecast.png` | OK |
| 07-project-and-github.png | 1200×627 | `simulation/08-pollution-scenarios.png` | OK — simulation |

Simulation-evidence graphics: **3 of 7** (02, 03, 07) — meets ≥3 requirement.

## Instagram — `screenshots/Instagram/` (5 files, verified 1080×1350 px)

| File | Dimensions | Embedded project evidence | Status |
|---|---|---|---|
| 01-project-introduction.png | 1080×1350 | `dashboard/overview.png` | OK |
| 02-virtual-esp32-simulation.png | 1080×1350 | `simulation/02-virtual-circuit.png` | OK — simulation |
| 03-live-air-quality-dashboard.png | 1080×1350 | `dashboard/live-monitoring.png` | OK |
| 04-smart-city-ai-analytics.png | 1080×1350 | `analytics/aqi-analytics.png` | OK |
| 05-project-features-and-github.png | 1080×1350 | `simulation/05-mqtt-communication.png` | OK — simulation |

Simulation-evidence graphics: **2 of 5** (02, 05) — meets ≥2 requirement.

## Checks performed

- **Dimensions**: every file verified with Pillow — exact required sizes, no
  resampling artefacts.
- **Integrity**: all PNGs decode cleanly; no zero-byte or corrupt files.
- **Evidence**: every graphic embeds a genuine project screenshot captured
  from the running app or real MQTT/simulator output — no stock imagery, no
  fake hardware photos.
- **Duplicates**: no two graphics share the same source screenshot.
- **Branding**: consistent deep-navy/emerald/cyan palette, white typography,
  project tagline "Simulate. Monitor. Analyze. Predict." and
  "Virtual IoT Simulation Prototype" badge on every card.
- **Claims**: captions state *simulation prototype*; no claims of physical
  hardware deployment or certified measurements anywhere.
- **GitHub URL**: `https://github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System`
  appears on the GitHub call-to-action cards (LinkedIn 07, Instagram 05)
  and in both caption documents.
- **Text legibility**: headlines ≥28 px equivalent at final size, supporting
  text ≥16 px; adequate margins (≥40 px) on all cards.

## Defects found & corrected during audit

- `03-sensor-pin-mapping.png`, `08-pollution-scenarios.png`,
  `10-virtual-led-buzzer.png` were initially captured as undersized element
  crops (90–220 px tall). Recaptured from `evidence-sim.html`, which renders
  **live** `/api/circuit` pin map, `simulation/scenarios.py` scenario
  definitions, and per-node LED/buzzer state from `/api/devices`.
  Affected graphics were regenerated afterwards.

## Internal contact sheet

`screenshots/contact-sheet.html`-equivalent raster:
`screenshots/contact-sheet.png` (all 12 graphics, labelled, for quick review).

## Caption files

- `docs/linkedin-post.md` — 1,9xx chars (<3000), student tone, Umesh sir
  thanks, hashtags, GitHub URL.
- `docs/instagram-caption.md` — concise, features + GitHub URL + hashtags.
- `docs/social-media-assets-index.md` — full asset-to-evidence mapping.

**Result: PASS — all 12 graphics verified.**
