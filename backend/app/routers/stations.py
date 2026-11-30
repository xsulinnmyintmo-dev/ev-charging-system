import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.connection import get_db
from app.models.station import Station, Charger, Connector
from app.schemas.station import (
    StationCreate,
    StationUpdate,
    StationResponse,
    ChargerCreate,
    ChargerUpdate,
    ChargerResponse,
    ConnectorCreate,
    ConnectorResponse,
)
from app.core.deps import RoleChecker

router = APIRouter(tags=["Stations & Chargers"])

# --- Stations ---
@router.get("/stations", response_model=List[StationResponse])
async def list_stations(
    status: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Station)
        .options(selectinload(Station.chargers).selectinload(Charger.connectors))
        .offset(offset)
        .limit(limit)
    )
    if status:
        stmt = stmt.where(Station.status == status.upper())
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/stations", response_model=StationResponse, dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def create_station(station_in: StationCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Station).where(Station.station_code == station_in.station_code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Station code already exists")

    station = Station(**station_in.model_dump())
    db.add(station)
    await db.commit()
    await db.refresh(station)
    return station

@router.get("/stations/{station_id}", response_model=StationResponse)
async def get_station(station_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Station)
        .where(Station.id == station_id)
        .options(selectinload(Station.chargers).selectinload(Charger.connectors))
    )
    res = await db.execute(stmt)
    station = res.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    return station

@router.put("/stations/{station_id}", response_model=StationResponse, dependencies=[Depends(RoleChecker(["ADMIN", "STAFF"]))])
async def update_station(station_id: uuid.UUID, update_data: StationUpdate, db: AsyncSession = Depends(get_db)):
    stmt = select(Station).where(Station.id == station_id).options(selectinload(Station.chargers))
    res = await db.execute(stmt)
    station = res.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")

    for field, val in update_data.model_dump(exclude_unset=True).items():
        setattr(station, field, val)

    await db.commit()
    await db.refresh(station)
    return station

@router.delete("/stations/{station_id}", dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def delete_station(station_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Station).where(Station.id == station_id))
    station = res.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    await db.delete(station)
    await db.commit()
    return {"message": "Station successfully deleted"}

# --- Chargers ---
@router.get("/chargers", response_model=List[ChargerResponse])
async def list_chargers(
    station_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Charger).options(selectinload(Charger.connectors))
    if station_id:
        stmt = stmt.where(Charger.station_id == station_id)
    if status:
        stmt = stmt.where(Charger.status == status)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/chargers", response_model=ChargerResponse, dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def create_charger(charger_in: ChargerCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Charger).where(Charger.charger_code == charger_in.charger_code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Charger code already exists")

    charger = Charger(**charger_in.model_dump())
    db.add(charger)
    await db.commit()
    
    # Reload with connectors
    stmt = select(Charger).where(Charger.id == charger.id).options(selectinload(Charger.connectors))
    res = await db.execute(stmt)
    return res.scalar_one()

# --- Connectors ---
@router.post("/connectors", response_model=ConnectorResponse, dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def add_connector(connector_in: ConnectorCreate, db: AsyncSession = Depends(get_db)):
    conn = Connector(**connector_in.model_dump())
    db.add(conn)
    await db.commit()
    await db.refresh(conn)
    return conn
