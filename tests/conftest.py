import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./database/test_airquality.db")
os.environ.setdefault("EMBEDDED_MQTT_BROKER", "0")
