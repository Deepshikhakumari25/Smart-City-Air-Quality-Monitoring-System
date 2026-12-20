"""Recapture defective element screenshots with precise selectors."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(ROOT, "screenshots")
BASE = "http://localhost:8000"

with sync_playwright() as p:
    browser = None
    for ch in ("msedge", "chrome"):
        try:
            browser = p.chromium.launch(channel=ch); break
        except Exception:
            pass
    if browser is None:
        browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # 03 pin mapping: the grid containing GPIO pin cards
    page.goto(BASE + "/circuit", wait_until="networkidle")
    page.wait_for_timeout(2000)
    pin = page.locator("xpath=//div[contains(@class,'grid') and .//text()[contains(.,'MQ135_AO')]]").last
    pin.scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    pin.screenshot(path=os.path.join(SHOT, "simulation", "03-sensor-pin-mapping.png"))
    print("pin ok")

    # 08/10: devices table card (contains AIR-001 and Firmware header)
    page.goto(BASE + "/devices", wait_until="networkidle")
    page.wait_for_timeout(2000)
    tbl = page.locator("div.overflow-x-auto", has_text="AIR-001").first
    tbl.scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    tbl.screenshot(path=os.path.join(SHOT, "simulation", "08-pollution-scenarios.png"))
    tbl.screenshot(path=os.path.join(SHOT, "simulation", "10-virtual-led-buzzer.png"))
    print("table ok")
    browser.close()
