from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
import uuid
from app.schemas.user import UserResponse

# Vehicle Schemas
class VehicleBase(BaseModel):
    brand: str
    model: str
    license_plate: str
    vin: Optional[str] = None
    battery_capacity_kwh: Decimal
    connector_type: str

class VehicleCreate(VehicleBase):
    customer_id: Optional[uuid.UUID] = None

class VehicleUpdate(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    license_plate: Optional[str] = None
    vin: Optional[str] = None
    battery_capacity_kwh: Optional[Decimal] = None
    connector_type: Optional[str] = None

class VehicleResponse(VehicleBase):
    id: uuid.UUID
    customer_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

# Customer Schemas
class CustomerBase(BaseModel):
    customer_code: str
    rfid_tag: Optional[str] = None
    account_balance: Decimal = Decimal("0.00")

class CustomerCreate(CustomerBase):
    user_id: uuid.UUID

class CustomerUpdate(BaseModel):
    rfid_tag: Optional[str] = None
    account_balance: Optional[Decimal] = None

class CustomerResponse(CustomerBase):
    id: uuid.UUID
    user_id: uuid.UUID
    user: Optional[UserResponse] = None
    vehicles: List[VehicleResponse] = []
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True
