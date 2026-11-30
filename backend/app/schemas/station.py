from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
import uuid

# Connector Schemas
class ConnectorBase(BaseModel):
    connector_index: int
    connector_type: str  # CCS2, Type 2, CHAdeMO, GB/T
    max_power_kw: Decimal
    max_voltage: Decimal
    max_current: Decimal
    status: str = "Available"

class ConnectorCreate(ConnectorBase):
    charger_id: uuid.UUID

class ConnectorResponse(ConnectorBase):
    id: uuid.UUID
    charger_id: uuid.UUID
    created_at: datetime
    class Config:
        from_attributes = True

# Charger Schemas
class ChargerBase(BaseModel):
    charger_code: str
    name: str
    manufacturer: str
    model: str
    serial_number: str
    status: str = "Available"
    ocpp_protocol: str = "ocpp1.6"

class ChargerCreate(ChargerBase):
    station_id: uuid.UUID

class ChargerUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    ocpp_protocol: Optional[str] = None

class ChargerResponse(ChargerBase):
    id: uuid.UUID
    station_id: uuid.UUID
    last_heartbeat: Optional[datetime] = None
    connectors: List[ConnectorResponse] = []
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

# Station Schemas
class StationBase(BaseModel):
    station_code: str
    name: str
    address: str
    latitude: Decimal
    longitude: Decimal
    max_power_kw: Decimal = Decimal("150.00")
    status: str = "ACTIVE"

class StationCreate(StationBase):
    pass

class StationUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    max_power_kw: Optional[Decimal] = None
    status: Optional[str] = None

class StationResponse(StationBase):
    id: uuid.UUID
    chargers: List[ChargerResponse] = []
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True
