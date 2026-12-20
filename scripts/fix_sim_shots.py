"""Recapture 03/08/10 from evidence-sim.html (real API + scenario data)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.join(ROOT, "screenshots", "simulation")
URL = "file:///" + os.path.join(SIM, "evidence-sim.html").replace("\\", "/")

with sync_playwright() as p:
    browser = None
    for ch in ("msedge", "chrome"):
        try:
            browser = p.chromium.launch(channel=ch)
            break
        except Exception:
            pass
    if browser is None:
        browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(URL)
    page.wait_for_timeout(800)
    for cid, name in [
        ("#pinmap", "03-sensor-pin-mapping.png"),
        ("#scenarios", "08-pollution-scenarios.png"),
        ("#actuators", "10-virtual-led-buzzer.png"),
    ]:
        page.locator(cid).screenshot(path=os.path.join(SIM, name))
        print("captured", name)
    browser.close()
