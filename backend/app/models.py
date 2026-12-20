"""SQLAlchemy models for devices, readings, alerts and calibrations."""
from __future__ import annotations

import time

from sqlalchemy import (Boolean, Column, DateTime, Float, ForeignKey, Index,
                        Integer, String, Text)
from sqlalchemy.orm import relationship

from .database import Base


def _now() -> float:
    return time.time()


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(32), unique=True, nullable=False, index=True)
    name = Column(String(128), nullable=False)
    zone = Column(String(64), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    online = Column(Boolean, default=False)
    last_seen = Column(Float, default=0.0)
    firmware_version = Column(String(64), default="virtual-esp32-firmware/1.0")
    led_state = Column(String(64), default='{"green":1,"yellow":0,"red":0}')
    buzzer = Column(Boolean, default=False)
    scenario = Column(String(64), nullable=True)
    created_at = Column(Float, default=_now)

    readings = relationship("Reading", back_populates="device",
                            cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="device",
                          cascade="all, delete-orphan")


class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    device_code = Column(String(32), nullable=False, index=True)
    timestamp = Column(Float, nullable=False, index=True)
    iso_timestamp = Column(String(64), nullable=True)
    simulation = Column(Boolean, default=True)
    available = Column(Boolean, default=True)

    pm1_0 = Column(Float, nullable=True)
    pm2_5 = Column(Float, nullable=True)
    pm10 = Column(Float, nullable=True)
    temperature_c = Column(Float, nullable=True)
    humidity_pct = Column(Float, nullable=True)
    gas_proxy = Column(Float, nullable=True)
    aqi_proxy = Column(Float, nullable=True)
    co_ppm = Column(Float, nullable=True)
    co2_ppm = Column(Float, nullable=True)
    aqi = Column(Float, nullable=True)          # Simulated AQI Estimate (CPCB method)
    aqi_category = Column(String(32), nullable=True)
    aqi_label = Column(String(64), nullable=True)

    raw_json = Column(Text, nullable=True)

    device = relationship("Device", back_populates="readings")

    __table_args__ = (
        Index("ix_readings_device_ts", "device_code", "timestamp"),
    )


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    device_code = Column(String(32), nullable=False, index=True)
    metric = Column(String(32), nullable=False)      # pm2_5, pm10, co2, co, gas, temp
    severity = Column(String(16), nullable=False)    # moderate, high, critical
    value = Column(Float, nullable=True)
    threshold = Column(Float, nullable=True)
    message = Column(Text, nullable=True)
    status = Column(String(16), default="active")   # active, acknowledged, resolved
    dedup_key = Column(String(128), nullable=True, index=True)
    created_at = Column(Float, default=_now, index=True)
    last_seen = Column(Float, default=_now)
    resolved_at = Column(Float, nullable=True)

    device = relationship("Device", back_populates="alerts")


class Calibration(Base):
    __tablename__ = "calibrations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    device_code = Column(String(32), nullable=False, index=True)
    sensor = Column(String(32), nullable=False)       # MQ135, PMS5003, DHT22
    reference_value = Column(Float, nullable=True)
    simulated_value = Column(Float, nullable=True)
    offset = Column(Float, nullable=True)
    before_aqi = Column(Float, nullable=True)
    after_aqi = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(Float, default=_now)
