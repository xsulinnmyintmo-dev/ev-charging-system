import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.connection import get_db
from app.models.user import User
from app.models.customer import Customer, Vehicle
from app.schemas.customer import (
    CustomerResponse,
    CustomerUpdate,
    VehicleCreate,
    VehicleResponse,
    VehicleUpdate,
)
from app.core.deps import get_current_user, RoleChecker

router = APIRouter(tags=["Customers & Vehicles"])

# --- Customers ---
@router.get("/customers", response_model=List[CustomerResponse], dependencies=[Depends(RoleChecker(["ADMIN", "STAFF"]))])
async def list_customers(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Customer)
        .options(
            selectinload(Customer.user).selectinload(User.role),
            selectinload(Customer.vehicles),
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()

@router.get("/customers/me", response_model=CustomerResponse)
async def get_my_customer_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Customer)
        .where(Customer.user_id == current_user.id)
        .options(
            selectinload(Customer.user).selectinload(User.role),
            selectinload(Customer.vehicles),
        )
    )
    res = await db.execute(stmt)
    customer = res.scalar_one_or_none()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")
    return customer

# --- Vehicles ---
@router.get("/vehicles", response_model=List[VehicleResponse])
async def list_vehicles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # If admin or staff, can list all, else list user's vehicles
    if current_user.role and current_user.role.name.upper() in ["ADMIN", "STAFF"]:
        stmt = select(Vehicle)
    else:
        # Find customer id
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        cust_id = c_res.scalar_one_or_none()
        if not cust_id:
            return []
        stmt = select(Vehicle).where(Vehicle.customer_id == cust_id)

    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/vehicles", response_model=VehicleResponse)
async def add_vehicle(
    vehicle_in: VehicleCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Resolve customer id
    if vehicle_in.customer_id and current_user.role and current_user.role.name.upper() in ["ADMIN", "STAFF"]:
        target_customer_id = vehicle_in.customer_id
    else:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        target_customer_id = c_res.scalar_one_or_none()
        if not target_customer_id:
            raise HTTPException(status_code=400, detail="User does not have an active customer profile")

    # Check license plate uniqueness
    existing = await db.execute(select(Vehicle).where(Vehicle.license_plate == vehicle_in.license_plate))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Vehicle license plate already registered")

    vehicle_data = vehicle_in.model_dump(exclude={"customer_id"})
    vehicle = Vehicle(**vehicle_data, customer_id=target_customer_id)
    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)
    return vehicle

@router.delete("/vehicles/{vehicle_id}")
async def remove_vehicle(
    vehicle_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Vehicle).where(Vehicle.id == vehicle_id)
    res = await db.execute(stmt)
    vehicle = res.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # Check permission
    if current_user.role and current_user.role.name.upper() not in ["ADMIN", "STAFF"]:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        user_cust_id = c_res.scalar_one_or_none()
        if vehicle.customer_id != user_cust_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this vehicle")

    await db.delete(vehicle)
    await db.commit()
    return {"message": "Vehicle removed successfully"}
