from pydantic import BaseModel, Field
from typing import Optional, List, Any
from decimal import Decimal
from datetime import datetime
import uuid

# Tariff Schemas
class TariffBase(BaseModel):
    name: str
    description: Optional[str] = None
    base_fee: Decimal = Decimal("0.00")
    price_per_kwh: Decimal
    idle_fee_per_min: Decimal = Decimal("0.00")
    is_active: bool = True

class TariffCreate(TariffBase):
    pass

class TariffResponse(TariffBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

# Meter Value Schemas
class MeterValueCreate(BaseModel):
    session_id: uuid.UUID
    timestamp: Optional[datetime] = None
    energy_active_import_register: Decimal  # Wh
    power_active_import: Optional[Decimal] = None  # kW
    current_offered: Optional[Decimal] = None  # A
    voltage: Optional[Decimal] = None  # V
    soc_percentage: Optional[Decimal] = None  # %

class MeterValueResponse(MeterValueCreate):
    id: uuid.UUID
    timestamp: datetime
    created_at: datetime
    class Config:
        from_attributes = True

# Session Schemas
class SessionStartRequest(BaseModel):
    connector_id: uuid.UUID
    vehicle_id: uuid.UUID
    tariff_id: Optional[uuid.UUID] = None

class SessionStopRequest(BaseModel):
    session_id: uuid.UUID
    meter_stop_wh: Optional[Decimal] = None
    stop_reason: Optional[str] = "CustomerRequested"

class ChargingSessionResponse(BaseModel):
    id: uuid.UUID
    session_code: str
    customer_id: uuid.UUID
    vehicle_id: uuid.UUID
    connector_id: uuid.UUID
    tariff_id: uuid.UUID
    transaction_id: Optional[int] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    meter_start_wh: Decimal
    meter_stop_wh: Optional[Decimal] = None
    total_kwh: Decimal
    total_cost: Decimal
    status: str
    stop_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

# Invoice Schemas
class InvoiceResponse(BaseModel):
    id: uuid.UUID
    invoice_number: str
    session_id: uuid.UUID
    customer_id: uuid.UUID
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

# Payment Schemas
class PaymentCreate(BaseModel):
    invoice_id: uuid.UUID
    payment_method: str = "SIMULATED_CARD"

class PaymentResponse(BaseModel):
    id: uuid.UUID
    invoice_id: uuid.UUID
    amount: Decimal
    payment_method: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True
