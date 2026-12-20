"""Capture Part-2 evidence screenshots (real app + real captured data)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(ROOT, "screenshots")
BASE = "http://localhost:8000"


def launch(p):
    for channel in ("msedge", "chrome"):
        try:
            return p.chromium.launch(channel=channel)
        except Exception:
            continue
    return p.chromium.launch()


def main():
    results = []
    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        def snap(name, path, full=False):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            page.screenshot(path=path, full_page=full)
            results.append((name, os.path.getsize(path)))
            print("captured", name)

        # --- evidence pages (file://) ---
        ev_dir = os.path.join(SHOT, "simulation")
        page.goto("file:///" + os.path.join(ev_dir, "evidence-mqtt.html").replace("\\", "/"))
        page.wait_for_timeout(800)
        snap("05-mqtt-communication", os.path.join(ev_dir, "05-mqtt-communication.png"), full=True)
        # JSON payload card only
        card = page.locator(".card", has_text="Raw JSON payload")
        card.screenshot(path=os.path.join(ev_dir, "06-mqtt-json-payload.png"))
        results.append(("06-mqtt-json-payload", os.path.getsize(os.path.join(ev_dir, "06-mqtt-json-payload.png"))))
        print("captured 06-mqtt-json-payload")

        page.goto("file:///" + os.path.join(ev_dir, "evidence-failure.html").replace("\\", "/"))
        page.wait_for_timeout(800)
        snap("09-sensor-failure-recovery", os.path.join(ev_dir, "09-sensor-failure-recovery.png"), full=True)

        # --- app pages ---
        page.goto(BASE + "/circuit", wait_until="networkidle")
        page.wait_for_timeout(2000)
        svg = page.locator("svg").first
        svg.screenshot(path=os.path.join(ev_dir, "01-virtual-esp32-overview.png"))
        results.append(("01-virtual-esp32-overview", os.path.getsize(os.path.join(ev_dir, "01-virtual-esp32-overview.png"))))
        print("captured 01-virtual-esp32-overview")
        snap("02-virtual-circuit", os.path.join(ev_dir, "02-virtual-circuit.png"))
        pin = page.locator("div.grid", has_text="MQ135_AO").first
        pin.screenshot(path=os.path.join(ev_dir, "03-sensor-pin-mapping.png"))
        results.append(("03-sensor-pin-mapping", os.path.getsize(os.path.join(ev_dir, "03-sensor-pin-mapping.png"))))
        print("captured 03-sensor-pin-mapping")

        page.goto(BASE + "/live", wait_until="networkidle")
        page.wait_for_timeout(2500)
        snap("04-sensor-readings", os.path.join(ev_dir, "04-sensor-readings.png"))

        page.goto(BASE + "/devices", wait_until="networkidle")
        page.wait_for_timeout(2000)
        snap("07-five-virtual-nodes", os.path.join(ev_dir, "07-five-virtual-nodes.png"), full=True)
        # scenarios column + LED/buzzer evidence: clip the table card
        tbl = page.locator(".overflow-x-auto").first
        tbl.screenshot(path=os.path.join(ev_dir, "08-pollution-scenarios.png"))
        results.append(("08-pollution-scenarios", os.path.getsize(os.path.join(ev_dir, "08-pollution-scenarios.png"))))
        print("captured 08-pollution-scenarios")
        tbl.screenshot(path=os.path.join(ev_dir, "10-virtual-led-buzzer.png"))
        results.append(("10-virtual-led-buzzer", os.path.getsize(os.path.join(ev_dir, "10-virtual-led-buzzer.png"))))
        print("captured 10-virtual-led-buzzer")

        # --- dashboard extras ---
        dash = os.path.join(SHOT, "dashboard")
        page.goto(BASE + "/map", wait_until="networkidle")
        page.wait_for_timeout(3000)
        snap("05-station-comparison", os.path.join(dash, "05-station-comparison.png"), full=True)

        mob = browser.new_page(viewport={"width": 390, "height": 844})
        mob.goto(BASE + "/", wait_until="networkidle")
        mob.wait_for_timeout(2500)
        mob.screenshot(path=os.path.join(dash, "12-responsive-mobile.png"))
        results.append(("12-responsive-mobile", os.path.getsize(os.path.join(dash, "12-responsive-mobile.png"))))
        print("captured 12-responsive-mobile")
        mob.close()

        browser.close()

    print("done:", len(results), "captures")


if __name__ == "__main__":
    main()
