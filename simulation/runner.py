"""Simulation runner: runs all five virtual ESP32 nodes and publishes over MQTT.

Usage:
    py -m simulation.runner            # run all nodes
    py -m simulation.runner --nodes AIR-001,AIR-003
    py -m simulation.runner --scenario traffic_pollution
    py -m simulation.runner --interval 2 --duration 60
"""
from __future__ import annotations

import argparse
import logging
import os
import signal
import sys
import time

# allow running as `py -m simulation.runner` from repo root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.nodes import NODES, NODE_MAP
from simulation.virtual_esp32.node import VirtualNode
from simulation.mqtt_client import MQTTPublisher
from simulation.scenarios import SCENARIOS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("sim.runner")


def main() -> int:
    parser = argparse.ArgumentParser(description="Virtual ESP32 node simulator")
    parser.add_argument("--nodes", default=None,
                        help="Comma-separated device ids (default: all)")
    parser.add_argument("--scenario", default=None,
                        choices=list(SCENARIOS.keys()) + [None],
                        help="Override scenario for all selected nodes")
    parser.add_argument("--interval", type=float, default=None,
                        help="Publish interval seconds (default SIM_PUBLISH_INTERVAL or 5)")
    parser.add_argument("--duration", type=float, default=None,
                        help="Run for N seconds then exit (default: forever)")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--inject-failures", action="store_true",
                        help="Periodically inject simulated failures/recoveries")
    args = parser.parse_args()

    interval = args.interval or float(os.getenv("SIM_PUBLISH_INTERVAL", "5"))
    seed = args.seed if args.seed is not None else int(os.getenv("SIM_SEED", "42"))

    node_ids = args.nodes.split(",") if args.nodes else [n["device_id"] for n in NODES]
    nodes = [VirtualNode(NODE_MAP[nid], seed=seed,
                         sample_interval=interval,
                         scenario_override=args.scenario)
             for nid in node_ids]

    publisher = MQTTPublisher(client_id="airquality-sim")

    # Command subscription: recover/restart commands per node
    def on_command(device_id, topic, payload):
        cmd = payload.get("command")
        node = next((n for n in nodes if n.device_id == device_id), None)
        if not node:
            return
        logger.info("Command for %s: %s", device_id, cmd)
        if cmd == "recover":
            node.recover()
            node.firmware._log("[CMD] recover received via MQTT")
        elif cmd == "restart":
            node.recover()
            node.firmware.boot()
            node.firmware._log("[CMD] restart received via MQTT")

    for n in nodes:
        publisher.subscribe_commands(n.device_id, on_command)

    logger.info("Simulation started: %d node(s), interval=%.1fs, seed=%d",
                len(nodes), interval, seed)
    for n in nodes:
        logger.info("  %s (%s) scenario=%s", n.device_id, n.info["name"],
                    n.scenario.name)

    stop = {"flag": False}

    def _sig(*_):
        stop["flag"] = True

    signal.signal(signal.SIGINT, _sig)
    try:
        signal.signal(signal.SIGTERM, _sig)
    except Exception:
        pass

    start = time.time()
    tick = 0
    failure_timer = 0.0

    while not stop["flag"]:
        if args.duration and (time.time() - start) >= args.duration:
            break
        tick += 1
        for node in nodes:
            payload = node.sample()
            publisher.publish_data(node.device_id, payload)
            hb = node.maybe_heartbeat()
            if hb:
                publisher.publish_status(node.device_id, hb)
            if args.inject_failures:
                failure_timer += interval
                if failure_timer >= 120 and tick % 24 == 0:
                    victim = nodes[tick % len(nodes)]
                    if victim.online:
                        logger.warning("Injecting failure into %s", victim.device_id)
                        publisher.publish_status(
                            victim.device_id,
                            victim.firmware.status_payload(online=False,
                                                           extra={"reason": "simulated_failure"}))
                        victim.inject_failure()
                    else:
                        logger.info("Recovering %s", victim.device_id)
                        victim.recover()
                        publisher.publish_status(victim.device_id,
                                                 victim.firmware.status_payload(online=True))
        time.sleep(interval)

    publisher.close()
    logger.info("Simulation stopped after %.1fs", time.time() - start)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
