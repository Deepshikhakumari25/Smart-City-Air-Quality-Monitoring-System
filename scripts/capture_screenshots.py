"""Capture real screenshots of the running app into screenshots/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE = os.getenv("E2E_BASE_URL", "http://localhost:8000")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    ("/", "dashboard/overview.png"),
    ("/live", "dashboard/live-monitoring.png"),
    ("/map", "dashboard/city-map.png"),
    ("/sensor/AIR-003", "dashboard/sensor-details.png"),
    ("/aqi", "analytics/aqi-analytics.png"),
    ("/history", "analytics/historical-trends.png"),
    ("/forecast", "analytics/forecast.png"),
    ("/anomalies", "analytics/anomalies.png"),
    ("/alerts", "alerts/alert-center.png"),
    ("/circuit", "simulation/circuit-simulator.png"),
    ("/enclosure", "simulation/enclosure.png"),
    ("/calibration", "simulation/calibration.png"),
    ("/devices", "dashboard/device-management.png"),
    ("/citizen", "dashboard/citizen.png"),
    ("/settings", "dashboard/settings.png"),
]


def main() -> int:
    from playwright.sync_api import sync_playwright
    captured = 0
    with sync_playwright() as p:
        browser = None
        for channel in ("msedge", "chrome"):
            try:
                browser = p.chromium.launch(channel=channel)
                break
            except Exception:
                continue
        if browser is None:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for route, rel in PAGES:
            try:
                page.goto(f"{BASE}{route}", wait_until="networkidle",
                          timeout=30000)
                page.wait_for_timeout(2500)
                out = os.path.join(ROOT, "screenshots", rel)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                page.screenshot(path=out, full_page=False)
                print("captured", rel)
                captured += 1
            except Exception as exc:
                print("FAILED", route, exc)
        browser.close()
    print(f"{captured}/{len(PAGES)} screenshots captured")
    return 0 if captured == len(PAGES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
