"""Generate evidence HTML pages from real captured simulator/MQTT output."""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.join(ROOT, "screenshots", "simulation")

CSS = """
body{margin:0;background:#0b1220;color:#e2e8f0;font-family:'Segoe UI',system-ui,sans-serif;padding:28px}
h1{font-size:22px;color:#34d399;margin:0 0 4px}
.sub{color:#94a3b8;font-size:13px;margin-bottom:18px}
.card{background:#111a2e;border:1px solid #1e293b;border-radius:12px;padding:16px;margin-bottom:14px}
.tag{display:inline-block;background:#064e3b;color:#6ee7b7;border:1px solid #065f46;border-radius:999px;padding:2px 10px;font-size:11px;font-family:monospace;margin:2px}
pre{background:#0a0f1e;border:1px solid #1e293b;border-radius:8px;padding:12px;font-size:11px;overflow:auto;max-height:420px;color:#a5f3fc}
table{border-collapse:collapse;width:100%;font-size:12px}
td,th{padding:6px 8px;border-bottom:1px solid #1e293b;text-align:left}
th{color:#94a3b8;font-weight:600}
.ok{color:#34d399}.bad{color:#f87171}.warn{color:#fbbf24}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
"""


def page(title, sub, body):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>{CSS}</style></head><body>
<h1>{html.escape(title)}</h1><div class="sub">{html.escape(sub)}</div>
{body}</body></html>"""


def build_mqtt():
    with open(os.path.join(SIM, "mqtt_capture.json"), encoding="utf-8") as f:
        data = json.load(f)
    msgs = data["messages"]
    topics = sorted({m["topic"] for m in msgs})
    data_msgs = [m for m in msgs if m["topic"].endswith("/data")]
    status_msgs = [m for m in msgs if m["topic"].endswith("/status")]
    sample = data_msgs[0]["payload"] if data_msgs else {}

    topic_chips = "".join(f'<span class="tag">{html.escape(t)}</span>'
                          for t in topics)
    table_rows = "".join(
        f"<tr><td class='ok'>{html.escape(m['topic'])}</td>"
        f"<td>{m['payload'].get('device_id','—')}</td>"
        f"<td>{m['payload'].get('type','—')}</td>"
        f"<td>{'yes' if m['payload'].get('simulation') else 'NO'}</td></tr>"
        for m in msgs[:20])

    body = f"""
<div class="card"><b>Broker:</b> {html.escape(data['broker'])}<br>
<b>Captured:</b> {data['captured_messages']} real MQTT messages in
{data['duration_s']}s — {len(data_msgs)} data + {len(status_msgs)} status</div>
<div class="card"><b>Active topics observed:</b><br>{topic_chips}</div>
<div class="grid">
<div class="card"><b>Message log (topic · device · type · simulation)</b>
<table><tr><th>Topic</th><th>Device</th><th>Type</th><th>Sim</th></tr>{table_rows}</table></div>
<div class="card"><b>Raw JSON payload — {html.escape(data_msgs[0]['topic'] if data_msgs else '')}</b>
<pre>{html.escape(json.dumps(sample, indent=2)[:6000])}</pre></div>
</div>"""
    out = os.path.join(SIM, "evidence-mqtt.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page("MQTT Communication — Live Broker Capture",
                     "Real messages captured from airquality/# on the embedded amqtt broker",
                     body))
    print("wrote", out)


def build_failure():
    with open(os.path.join(SIM, "failure_evidence.json"), encoding="utf-8") as f:
        data = json.load(f)
    cards = []
    for stage in data["sequence"]:
        p = stage["payload"]
        h = stage.get("health", {})
        sensors = h.get("sensors", {})
        sensor_rows = "".join(
            f"<tr><td>{name}</td><td class='{'bad' if s.get('status')=='failed' else 'ok'}'>{s.get('status')}</td></tr>"
            for name, s in sensors.items())
        cards.append(f"""
<div class="card"><b>{html.escape(stage['stage'])}</b><br>
Payload <code>online={p.get('online','n/a')}</code> ·
<code>available={p.get('available','n/a')}</code> ·
<code>simulation={p.get('simulation')}</code><br>
<table><tr><th>Sensor</th><th>Status</th></tr>{sensor_rows}</table>
{('<pre>'+html.escape(json.dumps({k:v for k,v in p.items() if k in ('device_id','type','online','available','simulation','reason')}, indent=2))+'</pre>') if stage['stage']!='normal_sample' else ''}
</div>""")
    logs = "\n".join(data["firmware_logs"])
    body = f"""
<div class="card"><b>Sensor failure &amp; recovery — real simulator output</b><br>
{html.escape(data['note'])}</div>
<div class="grid">{''.join(cards)}</div>
<div class="card"><b>Virtual firmware log</b><pre>{html.escape(logs)}</pre></div>"""
    out = os.path.join(SIM, "evidence-failure.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page("Sensor Failure & Recovery — Simulator Evidence",
                     "inject_failure() → offline payload → recover() → healthy sample (AIR-005)",
                     body))
    print("wrote", out)


def build_sim():
    """Pin map + scenarios + LED/buzzer evidence from real API/simulator data."""
    with open(os.path.join(SIM, "circuit_api.json"), encoding="utf-8") as f:
        circuit = json.load(f)
    with open(os.path.join(SIM, "devices_api.json"), encoding="utf-8") as f:
        devices = json.load(f)["devices"]
    with open(os.path.join(SIM, "scenarios_api.json"), encoding="utf-8") as f:
        scenarios = json.load(f)

    # --- pin map card ---
    pin_rows = "".join(
        f"<tr><td class='ok'>{html.escape(k)}</td><td>GPIO{v['gpio']}</td>"
        f"<td>{html.escape(v['mode'])}</td><td>{html.escape(v['direction'])}</td></tr>"
        for k, v in circuit["pin_map"].items())
    comp_rows = "".join(
        f"<tr><td>{html.escape(c['name'])}</td><td>{html.escape(c['type'])}</td></tr>"
        for c in circuit["components"])
    pin_card = f"""
<div class="card" id="pinmap"><b>Virtual ESP32 pin mapping — /api/circuit (live)</b>
<table><tr><th>Signal</th><th>GPIO</th><th>Mode</th><th>Dir</th></tr>{pin_rows}</table>
<br><b>Components:</b> {html.escape(', '.join(c['name'] for c in circuit['components']))}</div>"""

    # --- scenarios card ---
    node_map = scenarios.pop("_node_scenarios")
    scen_rows = "".join(
        f"<tr><td class='ok'>{html.escape(k)}</td><td>{s['description']}</td>"
        f"<td>PM2.5 ×{s['pm25_mult']}</td><td>gas ×{s['gas_mult']}</td>"
        f"<td>CO ×{s['co_mult']}</td><td>CO2 ×{s['co2_mult']}</td></tr>"
        for k, s in scenarios.items())
    live_rows = "".join(
        f"<tr><td>{d['device_id']}</td><td>{html.escape(d.get('zone') or '')}</td>"
        f"<td class='ok'>{html.escape(d.get('scenario') or '—')}</td></tr>"
        for d in devices)
    scen_card = f"""
<div class="card" id="scenarios"><b>Pollution scenarios — simulation/scenarios.py</b>
<table><tr><th>Scenario</th><th>Description</th><th>PM2.5</th><th>Gas</th><th>CO</th><th>CO2</th></tr>{scen_rows}</table>
<br><b>Live per-node scenario (from /api/devices)</b>
<table><tr><th>Node</th><th>Zone</th><th>Scenario</th></tr>{live_rows}</table></div>"""

    # --- LED/buzzer card ---
    act_rows = "".join(
        f"<tr><td>{d['device_id']}</td>"
        f"<td>{'<span class=ok>ONLINE</span>' if d['online'] else '<span class=bad>OFFLINE</span>'}</td>"
        f"<td class='warn'>{html.escape(d.get('led_state') or '{}')}</td>"
        f"<td class='{'bad' if d.get('buzzer') else ''}'>{'BEEPING' if d.get('buzzer') else 'off'}</td>"
        f"<td>{html.escape(d.get('firmware_version') or '')}</td></tr>"
        for d in devices)
    act_card = f"""
<div class="card" id="actuators"><b>Virtual RGB LED &amp; buzzer state — /api/devices (live)</b>
<table><tr><th>Node</th><th>Status</th><th>LED state (GPIO25/26/27)</th><th>Buzzer (GPIO18)</th><th>Firmware</th></tr>{act_rows}</table>
<br><span class="sub" style="font-size:11px">Actuator state is driven by the alert engine:
Normal → green idle, Moderate → yellow, High → red blink, Critical → red + buzzer.</span></div>"""

    body = pin_card + scen_card + act_card
    out = os.path.join(SIM, "evidence-sim.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page("Virtual ESP32 — Pin Map, Scenarios & Actuators",
                     "Real data: /api/circuit + /api/devices + simulation/scenarios.py",
                     body))
    print("wrote", out)


build_mqtt()
build_failure()
build_sim()
