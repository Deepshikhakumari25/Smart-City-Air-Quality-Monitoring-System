"""Virtual sensor models: MQ135, PMS5003, DHT22, CO, CO2.

All models produce *simulated* readings. Every reading dict includes
``"simulation": true`` and is never a physical measurement.
"""
from .mq135 import MQ135Sensor
from .pms5003 import PMS5003Sensor
from .dht22 import DHT22Sensor
from .gas_models import COSensor, CO2Sensor

__all__ = ["MQ135Sensor", "PMS5003Sensor", "DHT22Sensor", "COSensor", "CO2Sensor"]
