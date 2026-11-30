import uuid
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, Numeric, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin

class Customer(Base, TimestampMixin):
    __tablename__ = "customers"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    customer_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    rfid_tag: Mapped[Optional[str]] = mapped_column(String(64), unique=True, index=True, nullable=True)
    account_balance: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="customer")
    vehicles: Mapped[List["Vehicle"]] = relationship("Vehicle", back_populates="customer", cascade="all, delete-orphan")
    sessions: Mapped[List["ChargingSession"]] = relationship("ChargingSession", back_populates="customer")
    invoices: Mapped[List["Invoice"]] = relationship("Invoice", back_populates="customer")

class Vehicle(Base, TimestampMixin):
    __tablename__ = "vehicles"

    customer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    brand: Mapped[str] = mapped_column(String(50), nullable=False)
    model: Mapped[str] = mapped_column(String(50), nullable=False)
    license_plate: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    vin: Mapped[Optional[str]] = mapped_column(String(50), unique=True, index=True, nullable=True)
    battery_capacity_kwh: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    connector_type: Mapped[str] = mapped_column(String(30), nullable=False)  # e.g., CCS2, Type 2, CHAdeMO, GB/T

    customer: Mapped["Customer"] = relationship("Customer", back_populates="vehicles")
    sessions: Mapped[List["ChargingSession"]] = relationship("ChargingSession", back_populates="vehicle")
