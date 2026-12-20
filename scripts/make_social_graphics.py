"""Generate LinkedIn (1200x627) and Instagram (1080x1350) portfolio graphics.

Every graphic embeds GENUINE project screenshots occupying ~45-65% of the
canvas. Branding: deep navy, emerald, cyan, white type. Everything is labelled
as a virtual simulation prototype — no stock imagery, no fake hardware photos.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(ROOT, "screenshots")
OUT_LI = os.path.join(SHOT, "LinkedIn")
OUT_IG = os.path.join(SHOT, "Instagram")

NAVY_TOP = (11, 18, 32)
NAVY_BOT = (15, 30, 52)
EMERALD = (16, 185, 129)
CYAN = (34, 211, 238)
WHITE = (255, 255, 255)
GRAY = (203, 213, 225)

FD = r"C:\Windows\Fonts"
F_BOLD = os.path.join(FD, "arialbd.ttf")
F_REG = os.path.join(FD, "arial.ttf")

GITHUB_URL = "github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System"
BADGE = "Virtual IoT Simulation Prototype"


def font(size, bold=True):
    return ImageFont.truetype(F_BOLD if bold else F_REG, size)


def gradient(w, h):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def accent_bar(d, w, h, y=0, height=10):
    d.rectangle([0, y, w, y + height], fill=CYAN)
    d.rectangle([0, y + height, w, y + height + 3], fill=EMERALD)


def wrap(text, f, max_w, draw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def paste_shot(base, shot_path, box, radius=12, border=EMERALD):
    """Center-crop screenshot into box, rounded frame + border, pasted."""
    x, y, w, h = box
    im = Image.open(os.path.join(SHOT, shot_path)).convert("RGB")
    target_ar = w / h
    sw, sh = im.size
    if sw / sh > target_ar:
        nw = int(sh * target_ar)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / target_ar)
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((w, h), Image.LANCZOS)

    frame = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    shot_rgba = im.convert("RGBA")
    shot_rgba.putalpha(mask)
    frame.paste(shot_rgba, (4, 4), shot_rgba)
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([0, 0, w + 7, h + 7], radius + 4,
                         outline=border, width=3)
    base.paste(frame, (x - 4, y - 4), frame)


def badge(d, x, y, text=BADGE):
    f = font(13)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 24, y + 30], 15,
                        outline=EMERALD, width=2)
    d.text((x + 12, y + 6), text, font=f, fill=EMERALD)


def footer(d, w, h, text=GITHUB_URL):
    f = font(13, bold=False)
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, h - 32), text, font=f, fill=GRAY)


def draw_head(d, w, headline, sub, desc, y0=42, max_w=None):
    """Headline + cyan sub + wrapped grey description near the top."""
    max_w = max_w or (w - 120)
    d.text((60, y0), headline, font=font(38), fill=WHITE)
    d.text((60, y0 + 56), sub, font=font(19), fill=CYAN)
    y = y0 + 100
    for line in wrap(desc, font(15, False), max_w, d)[:2]:
        d.text((60, y), line, font=font(15, False), fill=GRAY)
        y += 24


# ---------------- LinkedIn 1200x627 ----------------
# Layout A: text band on top, two large screenshots side by side (~51% area).
def li_two(path, headline, sub, desc, shot_a, shot_b):
    W, H = 1200, 627
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H)
    draw_head(d, W, headline, sub, desc)
    paste_shot(img, shot_a, (60, 190, 520, 360))
    paste_shot(img, shot_b, (620, 190, 520, 360))
    badge(d, 60, 562)
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


# Layout B: collage — one large hero shot + two supporting shots (~51% area).
def li_collage(path, headline, sub, desc, main, small_top, small_bot):
    W, H = 1200, 627
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H)
    draw_head(d, W, headline, sub, desc)
    paste_shot(img, main, (60, 190, 650, 360))
    paste_shot(img, small_top, (730, 190, 410, 172))
    paste_shot(img, small_bot, (730, 374, 410, 176))
    badge(d, 60, 562)
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


LI_TWO = [
    ("01-project-cover.png", "Smart City Air Quality Monitoring",
     "AI-Enabled IoT System · CPCB AQI · Live Dashboard",
     "A complete IoT + AI pipeline for urban air-quality monitoring: five virtual "
     "ESP32 nodes streaming sensor telemetry over MQTT into a FastAPI backend, "
     "CPCB-method AQI estimates, smart alerts and a live React dashboard.",
     "dashboard/01-main-dashboard.png", "dashboard/10-citizen-dashboard.png"),
    ("02-system-architecture.png", "System Architecture",
     "Sensors → Virtual ESP32 → MQTT → FastAPI → React",
     "MQ135, PMS5003 and DHT22 sensor models run inside a virtual ESP32 firmware "
     "with GPIO-level pin mapping. Telemetry travels over real MQTT topics "
     "(airquality/{id}/data|status|alerts|commands) into an async ingestion "
     "pipeline backed by SQLite/PostgreSQL.",
     "simulation/02-virtual-circuit.png", "simulation/05-mqtt-communication.png"),
    ("03-virtual-iot-simulation.png", "Virtual IoT Simulation",
     "5 Nodes · 6 Pollution Scenarios · Failure Injection",
     "AIR-001 Residential, AIR-002 Industrial, AIR-003 Traffic, AIR-004 School, "
     "AIR-005 Green Zone — each an independent virtual ESP32 with noise, drift, "
     "missing readings and recoverable faults. Every payload is flagged "
     "simulation:true.",
     "simulation/04-sensor-readings.png", "simulation/07-five-virtual-nodes.png"),
    ("04-live-dashboard.png", "Live Monitoring Dashboard",
     "Real-Time AQI · PM2.5/PM10 · Temp · Humidity · CO/CO₂",
     "The dashboard streams live simulated telemetry over WebSocket: per-zone "
     "AQI badges, pollutant gauges, virtual LED/buzzer state and a scrolling "
     "readings table across all five nodes.",
     "dashboard/02-live-air-quality.png", "dashboard/03-pm25-pm10-monitoring.png"),
    ("05-smart-city-monitoring.png", "Smart City Map & Stations",
     "Leaflet + OpenStreetMap · Station Comparison",
     "All five monitoring nodes are geolocated on an interactive OpenStreetMap "
     "view with AQI-coloured markers, plus hour-level station comparison and "
     "offline detection.",
     "dashboard/04-smart-city-map.png", "dashboard/05-station-comparison.png"),
    ("06-ai-predictive-analytics.png", "AI Predictive Analytics",
     "ML Forecasting · Anomaly Detection · Trend Analytics",
     "scikit-learn RandomForest models forecast PM2.5/PM10 (MAE/RMSE evaluated "
     "on a held-out split) while IsolationForest flags anomalies; pandas "
     "aggregates power daily/weekly/monthly trends and a pollution heatmap.",
     "analytics/forecast.png", "analytics/anomalies.png"),
]

LI_COLLAGE = [
    ("07-project-and-github.png", "Project & GitHub",
     "Open Source · MIT License · Fully Documented",
     "Complete portfolio project: virtual ESP32 simulation engine, MQTT broker, "
     "FastAPI backend, React frontend, CPCB AQI engine, alert system, ML "
     "pipeline, 44 automated tests and full documentation — all open source.",
     "simulation/09-sensor-failure-recovery.png",
     "dashboard/09-alert-center.png",
     "analytics/aqi-analytics.png"),
]

# ---------------- Instagram 1080x1350 ----------------
# Layout A: headline + one large screenshot (~46-50% of canvas).
def ig_single(path, headline, sub, desc, shot):
    W, H = 1080, 1350
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H, height=12)
    d.text((60, 50), headline, font=font(44), fill=WHITE)
    d.text((60, 112), sub, font=font(22), fill=CYAN)
    y = 158
    for line in wrap(desc, font(18, False), W - 120, d)[:3]:
        d.text((60, y), line, font=font(18, False), fill=GRAY)
        y += 28
    paste_shot(img, shot, (60, 262, 960, 720))
    badge(d, 60, 1290)
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


# Layout B: headline + hero screenshot + two supporting screenshots (~53%).
def ig_hero2(path, headline, sub, desc, hero, s1, s2):
    W, H = 1080, 1350
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H, height=12)
    d.text((60, 50), headline, font=font(44), fill=WHITE)
    d.text((60, 112), sub, font=font(22), fill=CYAN)
    y = 158
    for line in wrap(desc, font(18, False), W - 120, d)[:3]:
        d.text((60, y), line, font=font(18, False), fill=GRAY)
        y += 28
    paste_shot(img, hero, (60, 258, 960, 540))
    paste_shot(img, s1, (60, 812, 470, 268))
    paste_shot(img, s2, (550, 812, 470, 268))
    badge(d, 60, 1290)
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


# Layout C: headline + two stacked large screenshots (~63%).
def ig_pair(path, headline, sub, desc, shot_a, shot_b):
    W, H = 1080, 1350
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H, height=12)
    d.text((60, 50), headline, font=font(44), fill=WHITE)
    d.text((60, 112), sub, font=font(22), fill=CYAN)
    y = 158
    for line in wrap(desc, font(18, False), W - 120, d)[:3]:
        d.text((60, y), line, font=font(18, False), fill=GRAY)
        y += 28
    paste_shot(img, shot_a, (60, 250, 960, 486))
    paste_shot(img, shot_b, (60, 744, 960, 486))
    badge(d, 60, 1290)
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


IG_SINGLE = [
    ("01-project-introduction.png", "Smart City Air Quality Monitor",
     "AI × IoT × Real-Time Analytics",
     "Monitor. Analyze. Predict. — an end-to-end smart-city air-quality "
     "platform built as a virtual IoT simulation prototype with five ESP32 "
     "nodes, MQTT telemetry and ML-powered forecasting.",
     "dashboard/01-main-dashboard.png"),
]

IG_HERO2 = [
    ("02-virtual-esp32-simulation.png", "Virtual ESP32 Simulation",
     "5 Nodes · Sensors · Scenarios · Faults",
     "MQ135 gas proxy, PMS5003 particulate sensor and DHT22 temperature/"
     "humidity inside a simulated ESP32 — with GPIO pin mapping, virtual "
     "LEDs, buzzer, heartbeat and failure recovery over real MQTT.",
     "simulation/02-virtual-circuit.png",
     "simulation/04-sensor-readings.png",
     "simulation/05-mqtt-communication.png"),
    ("04-smart-city-ai-analytics.png", "Smart City + AI Analytics",
     "Forecasting · Anomaly Detection · Heatmaps",
     "RandomForest PM2.5/PM10 forecasts, IsolationForest anomaly detection, "
     "station comparisons and hourly pollution heatmaps — all evaluated "
     "honestly on simulated data.",
     "analytics/forecast.png",
     "analytics/anomalies.png",
     "analytics/historical-trends.png"),
    ("05-project-features-and-github.png", "Features & GitHub",
     "CPCB AQI · Alerts · Calibration · Open Source",
     "CPCB-method AQI estimates (labelled simulated), hysteresis-based alert "
     "engine, virtual calibration records, citizen dashboard and 44 passing "
     "tests. Full source on GitHub.",
     "simulation/11-virtual-enclosure.png",
     "dashboard/09-alert-center.png",
     "analytics/aqi-analytics.png"),
]

IG_PAIR = [
    ("03-live-air-quality-dashboard.png", "Live Air Quality Dashboard",
     "Real-Time Simulated Telemetry",
     "Watch all five zones breathe: AQI badges, PM2.5/PM10 trends, temperature, "
     "humidity, CO and CO₂ — streamed live over WebSocket.",
     "dashboard/02-live-air-quality.png", "dashboard/03-pm25-pm10-monitoring.png"),
]


def main():
    os.makedirs(OUT_LI, exist_ok=True)
    os.makedirs(OUT_IG, exist_ok=True)
    for name, h, s, dsc, a, b in LI_TWO:
        li_two(os.path.join(OUT_LI, name), h, s, dsc, a, b)
    for name, h, s, dsc, main, t, bt in LI_COLLAGE:
        li_collage(os.path.join(OUT_LI, name), h, s, dsc, main, t, bt)
    for name, h, s, dsc, shot in IG_SINGLE:
        ig_single(os.path.join(OUT_IG, name), h, s, dsc, shot)
    for name, h, s, dsc, hero, s1, s2 in IG_HERO2:
        ig_hero2(os.path.join(OUT_IG, name), h, s, dsc, hero, s1, s2)
    for name, h, s, dsc, a, b in IG_PAIR:
        ig_pair(os.path.join(OUT_IG, name), h, s, dsc, a, b)


if __name__ == "__main__":
    main()
