"**""Capture live MQTT messages for evidence screenshots."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import paho.mqtt.client as mqtt

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "screenshots", "simulation", "mqtt_capture.json")
DURATION = float(os.getenv("MQTT_CAPTURE_SECONDS", "15"))

messages = []


def on_connect(client, userdata, flags, rc, properties=None):
    client.subscribe("airquality/#", qos=0)
    print("subscribed airquality/#")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
    except Exception:
        payload = {"_raw": msg.payload.decode(errors="replace")[:2000]}
    messages.append({"topic": msg.topic, "payload": payload,
                     "captured_at": time.time()})
    print("msg", msg.topic)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                     client_id=f"evidence-capture-{int(time.time())}")
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883, keepalive=30)
client.loop_start()
time.sleep(DURATION)
client.loop_stop()
client.disconnect()

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"broker": "embedded amqtt @ localhost:1883",
               "captured_messages": len(messages),
               "duration_s": DURATION,
               "messages": messages}, f, indent=2)
print(f"saved {len(messages)} messages -> {OUT}")
