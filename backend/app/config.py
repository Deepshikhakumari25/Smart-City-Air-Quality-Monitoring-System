"""Application configuration via environment variables / .env file."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # MQTT
    mqtt_host: str = "localhost"
    mqtt_port: int = 1883
    mqtt_username: str | None = None
    mqtt_password: str | None = None
    mqtt_qos: int = 1
    embedded_mqtt_broker: bool = True
    mqtt_topic_prefix: str = "airquality"

    # Database
    database_url: str = "sqlite+aiosqlite:///./database/airquality.db"

    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Simulation
    sim_sample_interval: float = 5.0
    sim_publish_interval: float = 5.0
    sim_enable_failures: bool = True
    sim_seed: int = 42

    # Alert thresholds (demo values - not universal health standards)
    alert_pm25_warn: float = 60.0
    alert_pm25_crit: float = 100.0
    alert_pm10_warn: float = 100.0
    alert_pm10_crit: float = 150.0
    alert_co2_warn: float = 800.0
    alert_co2_crit: float = 1000.0
    alert_co_warn: float = 4.0
    alert_co_crit: float = 9.0
    alert_gas_warn: float = 150.0
    alert_gas_crit: float = 250.0
    alert_temp_warn: float = 35.0
    alert_temp_crit: float = 40.0

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
