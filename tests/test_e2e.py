"""Playwright smoke tests for the frontend.

Requires the backend running on :8000 and the simulation running.
Run: py -m pytest tests/test_e2e.py -q
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE = os.getenv("E2E_BASE_URL", "http://localhost:8000")


def _backend_up() -> bool:
    import urllib.request
    try:
        urllib.request.urlopen(f"{BASE}/api/health", timeout=3)
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _backend_up(),
                                reason="backend not running on :8000")


@pytest.fixture(scope="module")
def page():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        # Prefer installed signed browsers (Edge/Chrome) — downloaded
        # Chromium binaries may be blocked by Application Control policy.
        browser = None
        for channel in ("msedge", "chrome"):
            try:
                browser = p.chromium.launch(channel=channel)
                break
            except Exception:
                continue
        if browser is None:
            browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1400, "height": 900})
        yield pg
        browser.close()


def test_overview_loads(page):
    page.goto(BASE + "/")
    page.wait_for_selector("text=City Overview Dashboard", timeout=15000)
    assert "Virtual Simulation Prototype" in page.content()


def test_live_monitoring(page):
    page.goto(BASE + "/live")
    page.wait_for_selector("text=Live Monitoring", timeout=15000)
    page.wait_for_timeout(3000)
    content = page.content()
    assert "AIR-001" in content or "PM2.5" in content


def test_map_page(page):
    page.goto(BASE + "/map")
    page.wait_for_selector(".leaflet-container", timeout=15000)


def test_alert_center(page):
    page.goto(BASE + "/alerts")
    page.wait_for_selector("text=Alert Center", timeout=15000)


def test_citizen_dashboard(page):
    page.goto(BASE + "/citizen")
    page.wait_for_selector("text=Citizen Dashboard", timeout=15000)


def test_circuit_page(page):
    page.goto(BASE + "/circuit")
    page.wait_for_selector("svg", timeout=15000)
    assert "GPIO34" in page.content()
