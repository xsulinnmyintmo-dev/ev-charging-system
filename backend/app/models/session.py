import uuid
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, Numeric, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin

class ChargingSession(Base, TimestampMixin):
    __tablename__ = "charging_sessions"

    session_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("vehicles.id", ondelete="RESTRICT"), nullable=False)
    connector_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("connectors.id", ondelete="RESTRICT"), nullable=False)
    tariff_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("tariffs.id", ondelete="RESTRICT"), nullable=False)
    
    transaction_id: Mapped[Optional[int]] = mapped_column(unique=True, index=True, nullable=True)  # OCPP transactionId
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    meter_start_wh: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    meter_stop_wh: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    total_kwh: Mapped[Decimal] = mapped_column(Numeric(10, 4), default=Decimal("0.0000"), nullable=False)
    total_cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", index=True, nullable=False)  # ACTIVE, COMPLETED, CANCELLED, FAILED
    stop_reason: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="sessions")
    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="sessions")
    connector: Mapped["Connector"] = relationship("Connector", back_populates="sessions")
    tariff: Mapped["Tariff"] = relationship("Tariff", back_populates="sessions")
    meter_values: Mapped[List["MeterValue"]] = relationship("MeterValue", back_populates="session", cascade="all, delete-orphan")
    invoice: Mapped[Optional["Invoice"]] = relationship("Invoice", back_populates="session", uselist=False)

class MeterValue(Base, TimestampMixin):
    __tablename__ = "meter_values"

    session_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("charging_sessions.id", ondelete="CASCADE"), index=True, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    energy_active_import_register: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)  # Wh total
    power_active_import: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)  # kW instantaneous
    current_offered: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2), nullable=True)  # Amperes
    voltage: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2), nullable=True)  # Volts
    soc_percentage: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)  # State of Charge %

    session: Mapped["ChargingSession"] = relationship("ChargingSession", back_populates="meter_values")
