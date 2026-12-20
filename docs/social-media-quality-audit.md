# Social Media Quality Audit

Audit date: 2026-12-20 (revised) · Latest commit: see `git log`

## Correction applied

The previous graphics embedded a **single small screenshot** (~28–41% of
canvas). All 12 graphics were **regenerated** with genuine project
screenshots occupying **~48–66%** of each canvas — multiple real captures
per graphic where the brief requires it. Layouts: LinkedIn = text band +
two large side-by-side shots (or a 3-shot collage for card 07); Instagram =
one large hero shot or hero + two supporting shots / two stacked shots.

## LinkedIn — `screenshots/LinkedIn/` (7 files, verified 1200×627 px)

| File | Dimensions | Screenshot coverage | Embedded genuine evidence | Category |
|---|---|---|---|---|
| 01-project-cover.png | 1200×627 | ~52% | main dashboard + citizen dashboard | dashboard ×2 |
| 02-system-architecture.png | 1200×627 | ~52% | virtual circuit + MQTT capture page | simulation ×2 |
| 03-virtual-iot-simulation.png | 1200×627 | ~52% | live sensor readings + five nodes | simulation ×2 |
| 04-live-dashboard.png | 1200×627 | ~52% | live air quality + PM2.5/PM10 monitoring | dashboard ×2 |
| 05-smart-city-monitoring.png | 1200×627 | ~52% | city map + station comparison | dashboard ×2 |
| 06-ai-predictive-analytics.png | 1200×627 | ~52% | forecast + anomaly detection | analytics ×2 |
| 07-project-and-github.png | 1200×627 | ~52% | failure/recovery (large) + alert center + AQI analytics | sim+dash+analytics |

Requirements check:
- Simulation screenshots prominent in **3** graphics (02, 03, 07) ✅
- Dashboard screenshots prominent in **4** graphics (01, 04, 05, 07) ✅
- Analytics screenshots prominent in **2** graphics (06, 07) ✅

## Instagram — `screenshots/Instagram/` (5 files, verified 1080×1350 px)

| File | Dimensions | Screenshot coverage | Embedded genuine evidence | Category |
|---|---|---|---|---|
| 01-project-introduction.png | 1080×1350 | ~48% | main dashboard (large) | dashboard |
| 02-virtual-esp32-simulation.png | 1080×1350 | ~54% | circuit + sensor readings + MQTT capture | simulation ×3 |
| 03-live-air-quality-dashboard.png | 1080×1350 | ~66% | live monitoring + PM2.5/PM10 (stacked) | dashboard ×2 |
| 04-smart-city-ai-analytics.png | 1080×1350 | ~54% | forecast + anomalies + historical trends | analytics ×3 |
| 05-project-features-and-github.png | 1080×1350 | ~54% | enclosure + alert center + AQI analytics | sim+dash+analytics |

All three categories — simulation, dashboard, analytics — appear across the
Instagram set ✅.

## Programmatic verification performed

- **Count**: exactly 7 LinkedIn + 5 Instagram PNGs, correct filenames ✅
- **Dimensions**: Pillow-verified — LinkedIn all 1200×627, Instagram all
  1080×1350 ✅
- **Screenshot coverage**: measured per-region pixel coverage — LinkedIn
  ~52% each, Instagram 48–66% ✅
- **Content integrity**: pixel stddev sampled inside every embedded
  screenshot region — all regions contain real rendered content (stddev
  11–95; no blank/placeholder areas) ✅
- **No duplicates**: no two graphics share an identical source set ✅
- **Branding**: deep navy gradient, emerald/cyan accents, white type,
  "Simulate. Monitor. Analyze. Predict." tagline, "Virtual IoT Simulation
  Prototype" badge and GitHub URL on every card ✅
- **Honesty**: captions state *simulation prototype*; no physical-hardware
  or certified-measurement claims anywhere ✅
- **GitHub URL**: footer on all 12 graphics + both caption docs ✅

## Internal contact sheet

`screenshots/contact-sheet.png` — all 12 regenerated graphics, labelled.

## Caption files

- `docs/linkedin-post.md`, `docs/instagram-caption.md`,
  `docs/social-media-assets-index.md` (updated with per-graphic sources).

**Result: PASS — all 12 graphics embed genuine, prominent project
screenshots.**
