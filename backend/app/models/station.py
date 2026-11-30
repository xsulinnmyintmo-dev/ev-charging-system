import uuid
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, Numeric, Integer, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin

class Station(Base, TimestampMixin):
    __tablename__ = "stations"

    station_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)
    max_power_kw: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=Decimal("150.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", index=True, nullable=False)  # ACTIVE, MAINTENANCE, OFFLINE

    chargers: Mapped[List["Charger"]] = relationship("Charger", back_populates="station", cascade="all, delete-orphan")

class Charger(Base, TimestampMixin):
    __tablename__ = "chargers"

    station_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False)
    charger_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    manufacturer: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    serial_number: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Available", index=True, nullable=False)
    # Statuses: Available, Preparing, Charging, SuspendedEVSE, SuspendedEV, Finishing, Reserved, Unavailable, Faulted, Offline
    ocpp_protocol: Mapped[str] = mapped_column(String(20), default="ocpp1.6", nullable=False)
    last_heartbeat: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    station: Mapped["Station"] = relationship("Station", back_populates="chargers")
    connectors: Mapped[List["Connector"]] = relationship("Connector", back_populates="charger", cascade="all, delete-orphan")
    events: Mapped[List["ChargerEvent"]] = relationship("ChargerEvent", back_populates="charger", cascade="all, delete-orphan")

class Connector(Base, TimestampMixin):
    __tablename__ = "connectors"

    charger_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("chargers.id", ondelete="CASCADE"), nullable=False)
    connector_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 1, 2...
    connector_type: Mapped[str] = mapped_column(String(30), nullable=False)  # CCS2, Type 2, CHAdeMO, GB/T
    max_power_kw: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    max_voltage: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    max_current: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Available", nullable=False)

    charger: Mapped["Charger"] = relationship("Charger", back_populates="connectors")
    sessions: Mapped[List["ChargingSession"]] = relationship("ChargingSession", back_populates="connector")

class ChargerEvent(Base, TimestampMixin):
    __tablename__ = "charger_events"

    charger_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("chargers.id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # StatusNotification, Error, BootNotification
    severity: Mapped[str] = mapped_column(String(20), default="INFO", nullable=False)
    message: Mapped[str] = mapped_column(String(500), nullable=False)

    charger: Mapped["Charger"] = relationship("Charger", back_populates="events")
