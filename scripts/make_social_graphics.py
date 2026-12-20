"""Generate LinkedIn (1200x627) and Instagram (1080x1350) portfolio graphics.

All graphics embed REAL project screenshots. Branding: deep navy, emerald,
cyan, white type. Labels everything as a virtual simulation prototype.
"""
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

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
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def paste_shot(base, shot_path, box, radius=14, border=EMERALD):
    """Fit screenshot into box (x,y,w,h), rounded frame + border."""
    x, y, w, h = box
    im = Image.open(shot_path).convert("RGB")
    # crop to target aspect then resize
    target_ar = w / h
    sw, sh = im.size
    if sw / sh > target_ar:
        nw = int(sh * target_ar); x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / target_ar); y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((w, h), Image.LANCZOS)

    frame = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    shot_rgba = im.convert("RGBA")
    shot_rgba.putalpha(mask)
    frame.paste(shot_rgba, (4, 4), shot_rgba)
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle([0, 0, w + 7, h + 7], radius + 4,
                        outline=border, width=3)
    base.paste(frame, (x - 4, y - 4), frame)


def footer(d, w, h, text="github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System"):
    f = font(13, bold=False)
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, h - 34), text, font=f, fill=GRAY)


def badge(d, x, y, text):
    f = font(13)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 24, y + 30], 15,
                        outline=EMERALD, width=2)
    d.text((x + 12, y + 6), text, font=f, fill=EMERALD)


# ---------------- LinkedIn 1200x627 ----------------
def linkedin(path, headline, sub, desc, shot, layout="right"):
    W, H = 1200, 627
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H)

    if layout == "right":
        tx, ty, tw = 60, 90, 560
        paste_shot(img, shot, (640, 110, 500, 430))
    else:  # bottom
        tx, ty, tw = 60, 80, W - 120
        paste_shot(img, shot, (90, 330, W - 180, 240))

    d.text((tx, ty), headline, font=font(40), fill=WHITE)
    d.text((tx, ty + 62), sub, font=font(20), fill=CYAN)
    y = ty + 110
    for line in wrap(desc, font(16, False), tw, d)[:4]:
        d.text((tx, y), line, font=font(16, False), fill=GRAY)
        y += 26
    badge(d, tx, H - 80, "Virtual IoT Simulation Prototype")
    footer(d, W, H)
    img.convert("RGB").save(path)
    print("wrote", path)


LI = [
    ("01-project-cover.png", "Smart City Air Quality Monitoring",
     "AI-Enabled IoT System · CPCB AQI · Live Dashboard",
     "A complete IoT + AI pipeline for urban air-quality monitoring: five virtual "
     "ESP32 nodes streaming sensor telemetry over MQTT into a FastAPI backend, "
     "CPCB-method AQI estimates, smart alerts and a live React dashboard.",
     "dashboard/overview.png", "right"),
    ("02-system-architecture.png", "System Architecture",
     "Sensors → Virtual ESP32 → MQTT → FastAPI → React",
     "MQ135, PMS5003 and DHT22 sensor models run inside a virtual ESP32 firmware "
     "with GPIO-level pin mapping. Telemetry travels over real MQTT topics "
     "(airquality/{id}/data|status|alerts|commands) into an async ingestion "
     "pipeline backed by SQLite/PostgreSQL.",
     "simulation/01-virtual-esp32-overview.png", "right"),
    ("03-virtual-iot-simulation.png", "Virtual IoT Simulation",
     "5 Nodes · 6 Pollution Scenarios · Failure Injection",
     "AIR-001 Residential, AIR-002 Industrial, AIR-003 Traffic, AIR-004 School, "
     "AIR-005 Green Zone — each an independent virtual ESP32 with noise, drift, "
     "missing readings and recoverable faults. Every payload is flagged "
     "simulation:true.",
     "simulation/07-five-virtual-nodes.png", "right"),
    ("04-live-dashboard.png", "Live Monitoring Dashboard",
     "Real-Time AQI · PM2.5/PM10 · Temp · Humidity · CO/CO₂",
     "The dashboard streams live simulated telemetry over WebSocket: per-zone "
     "AQI badges, pollutant gauges, virtual LED/buzzer state and a scrolling "
     "readings table across all five nodes.",
     "dashboard/live-monitoring.png", "right"),
    ("05-smart-city-monitoring.png", "Smart City Map & Stations",
     "Leaflet + OpenStreetMap · Station Comparison",
     "All five monitoring nodes are geolocated on an interactive OpenStreetMap "
     "view with AQI-coloured markers, plus hour-level station comparison and "
     "offline detection.",
     "dashboard/city-map.png", "right"),
    ("06-ai-predictive-analytics.png", "AI Predictive Analytics",
     "ML Forecasting · Anomaly Detection · Trend Analytics",
     "scikit-learn RandomForest models forecast PM2.5/PM10 (MAE/RMSE evaluated "
     "on a held-out split) while IsolationForest flags anomalies; pandas "
     "aggregates power daily/weekly/monthly trends and a pollution heatmap.",
     "analytics/forecast.png", "right"),
    ("07-project-and-github.png", "Project & GitHub",
     "Open Source · MIT License · Fully Documented",
     "Complete Part-1 portfolio project: simulation engine, MQTT broker, "
     "FastAPI backend, React frontend, CPCB AQI engine, alert system, ML "
     "pipeline, 44 automated tests and full documentation.",
     "simulation/08-pollution-scenarios.png", "right"),
]

# ---------------- Instagram 1080x1350 ----------------
def instagram(path, headline, sub, desc, shot):
    W, H = 1080, 1350
    img = gradient(W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    accent_bar(d, W, H, height=12)

    d.text((60, 60), headline, font=font(46), fill=WHITE)
    d.text((60, 130), sub, font=font(24), fill=CYAN)
    y = 190
    for line in wrap(desc, font(20, False), W - 120, d)[:5]:
        d.text((60, y), line, font=font(20, False), fill=GRAY)
        y += 32

    paste_shot(img, shot, (60, y + 30, W - 120, 620))
    badge(d, 60, H - 150, "Virtual IoT Simulation Prototype")
    footer(d, W, H, "github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System")
    img.convert("RGB").save(path)
    print("wrote", path)


IG = [
    ("01-project-introduction.png", "Smart City Air Quality Monitor",
     "AI × IoT × Real-Time Analytics",
     "Monitor. Analyze. Predict. — an end-to-end smart-city air-quality "
     "platform built as a virtual IoT simulation prototype with five ESP32 "
     "nodes, MQTT telemetry and ML-powered forecasting.",
     "dashboard/overview.png"),
    ("02-virtual-esp32-simulation.png", "Virtual ESP32 Simulation",
     "5 Nodes · Sensors · Scenarios · Faults",
     "MQ135 gas proxy, PMS5003 particulate sensor and DHT22 temperature/"
     "humidity inside a simulated ESP32 — with GPIO pin mapping, virtual "
     "LEDs, buzzer, heartbeat and failure recovery.",
     "simulation/02-virtual-circuit.png"),
    ("03-live-air-quality-dashboard.png", "Live Air Quality Dashboard",
     "Real-Time Simulated Telemetry",
     "Watch all five zones breathe: AQI badges, PM2.5/PM10 trends, temperature, "
     "humidity, CO and CO₂ — streamed live over WebSocket.",
     "dashboard/live-monitoring.png"),
    ("04-smart-city-ai-analytics.png", "Smart City + AI Analytics",
     "Forecasting · Anomaly Detection · Heatmaps",
     "RandomForest PM2.5/PM10 forecasts, IsolationForest anomaly detection, "
     "station comparisons and hourly pollution heatmaps — all evaluated "
     "honestly on simulated data.",
     "analytics/aqi-analytics.png"),
    ("05-project-features-and-github.png", "Features & GitHub",
     "CPCB AQI · Alerts · Calibration · Open Source",
     "CPCB-method AQI estimates (labelled simulated), hysteresis-based alert "
     "engine, virtual calibration records, citizen dashboard and 44 passing "
     "tests. Full source on GitHub.",
     "simulation/05-mqtt-communication.png"),
]


def main():
    os.makedirs(OUT_LI, exist_ok=True)
    os.makedirs(OUT_IG, exist_ok=True)
    for name, h, s, dsc, shot, layout in LI:
        linkedin(os.path.join(OUT_LI, name), h, s, dsc,
                 os.path.join(SHOT, shot), layout)
    for name, h, s, dsc, shot in IG:
        instagram(os.path.join(OUT_IG, name), h, s, dsc,
                  os.path.join(SHOT, shot))


if __name__ == "__main__":
    main()
