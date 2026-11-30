import uuid
from decimal import Decimal
from typing import List, Optional, Any
from sqlalchemy import String, Numeric, Boolean, ForeignKey, Uuid, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin

class Tariff(Base, TimestampMixin):
    __tablename__ = "tariffs"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    base_fee: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=Decimal("0.00"), nullable=False)
    price_per_kwh: Mapped[Decimal] = mapped_column(Numeric(8, 4), nullable=False)  # e.g., $0.2500 per kWh
    idle_fee_per_min: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    sessions: Mapped[List["ChargingSession"]] = relationship("ChargingSession", back_populates="tariff")

class Invoice(Base, TimestampMixin):
    __tablename__ = "invoices"

    invoice_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    session_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("charging_sessions.id", ondelete="RESTRICT"), unique=True, nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="UNPAID", index=True, nullable=False)  # UNPAID, PAID, VOID

    session: Mapped["ChargingSession"] = relationship("ChargingSession", back_populates="invoice")
    customer: Mapped["Customer"] = relationship("Customer", back_populates="invoices")
    payments: Mapped[List["Payment"]] = relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")

class Payment(Base, TimestampMixin):
    __tablename__ = "payments"

    invoice_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(50), nullable=False)  # CREDIT_CARD, WALLET, SIMULATED
    status: Mapped[str] = mapped_column(String(30), default="COMPLETED", nullable=False)  # PENDING, COMPLETED, FAILED

    invoice: Mapped["Invoice"] = relationship("Invoice", back_populates="payments")
    transactions: Mapped[List["Transaction"]] = relationship("Transaction", back_populates="payment", cascade="all, delete-orphan")

class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"

    payment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("payments.id", ondelete="CASCADE"), nullable=False)
    gateway_reference: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    metadata_json: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    payment: Mapped["Payment"] = relationship("Payment", back_populates="transactions")
