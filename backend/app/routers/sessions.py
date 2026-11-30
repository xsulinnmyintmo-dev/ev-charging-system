import uuid
import random
from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload

from app.database.connection import get_db
from app.models.user import User
from app.models.customer import Customer, Vehicle
from app.models.station import Charger, Connector
from app.models.session import ChargingSession, MeterValue
from app.models.billing import Tariff, Invoice, Payment, Transaction
from app.schemas.session_billing import (
    ChargingSessionResponse,
    SessionStartRequest,
    SessionStopRequest,
    MeterValueCreate,
    MeterValueResponse,
    TariffCreate,
    TariffResponse,
    InvoiceResponse,
    PaymentCreate,
    PaymentResponse,
)
from app.core.deps import get_current_user, RoleChecker

router = APIRouter(tags=["Charging Sessions & Billing"])

# --- Tariffs ---
@router.get("/tariffs", response_model=List[TariffResponse])
async def list_tariffs(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Tariff).where(Tariff.is_active == True))
    return res.scalars().all()

@router.post("/tariffs", response_model=TariffResponse, dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def create_tariff(tariff_in: TariffCreate, db: AsyncSession = Depends(get_db)):
    tariff = Tariff(**tariff_in.model_dump())
    db.add(tariff)
    await db.commit()
    await db.refresh(tariff)
    return tariff

# --- Charging Sessions ---
@router.get("/sessions", response_model=List[ChargingSessionResponse])
async def list_sessions(
    status: Optional[str] = None,
    customer_id: Optional[uuid.UUID] = None,
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ChargingSession).order_by(desc(ChargingSession.created_at)).limit(limit)

    # Scoping for customers vs admins/staff
    if current_user.role and current_user.role.name.upper() not in ["ADMIN", "STAFF"]:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        cust_id = c_res.scalar_one_or_none()
        if not cust_id:
            return []
        stmt = stmt.where(ChargingSession.customer_id == cust_id)
    elif customer_id:
        stmt = stmt.where(ChargingSession.customer_id == customer_id)

    if status:
        stmt = stmt.where(ChargingSession.status == status.upper())

    res = await db.execute(stmt)
    return res.scalars().all()

@router.get("/sessions/{session_id}", response_model=ChargingSessionResponse)
async def get_session(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ChargingSession).where(ChargingSession.id == session_id)
    res = await db.execute(stmt)
    session = res.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Charging session not found")

    if current_user.role and current_user.role.name.upper() not in ["ADMIN", "STAFF"]:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        cust_id = c_res.scalar_one_or_none()
        if session.customer_id != cust_id:
            raise HTTPException(status_code=403, detail="Not authorized to view this session")

    return session

@router.post("/sessions/start", response_model=ChargingSessionResponse)
async def start_charging_session(
    start_req: SessionStartRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Resolve customer
    c_res = await db.execute(select(Customer).where(Customer.user_id == current_user.id))
    customer = c_res.scalar_one_or_none()
    if not customer:
        raise HTTPException(status_code=400, detail="User does not have an active customer profile")

    # Check connector availability
    conn_res = await db.execute(select(Connector).where(Connector.id == start_req.connector_id))
    connector = conn_res.scalar_one_or_none()
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")
    if connector.status not in ["Available", "Preparing"]:
        raise HTTPException(status_code=400, detail=f"Connector is currently {connector.status}")

    # Check vehicle ownership
    v_res = await db.execute(select(Vehicle).where(Vehicle.id == start_req.vehicle_id))
    vehicle = v_res.scalar_one_or_none()
    if not vehicle or vehicle.customer_id != customer.id:
        raise HTTPException(status_code=400, detail="Vehicle does not belong to the current customer")

    # Resolve tariff
    if start_req.tariff_id:
        t_res = await db.execute(select(Tariff).where(Tariff.id == start_req.tariff_id))
        tariff = t_res.scalar_one_or_none()
    else:
        t_res = await db.execute(select(Tariff).where(Tariff.is_active == True).limit(1))
        tariff = t_res.scalar_one_or_none()

    if not tariff:
        raise HTTPException(status_code=400, detail="No active tariff available for session")

    # Update connector and charger status
    connector.status = "Charging"
    charger_res = await db.execute(select(Charger).where(Charger.id == connector.charger_id))
    charger = charger_res.scalar_one_or_none()
    if charger:
        charger.status = "Charging"

    # Create new session
    session = ChargingSession(
        session_code=f"SES-{uuid.uuid4().hex[:8].upper()}",
        customer_id=customer.id,
        vehicle_id=vehicle.id,
        connector_id=connector.id,
        tariff_id=tariff.id,
        transaction_id=random.randint(100000, 999999),
        start_time=datetime.now(timezone.utc),
        meter_start_wh=Decimal("0.00"),
        total_kwh=Decimal("0.0000"),
        total_cost=tariff.base_fee,
        status="ACTIVE",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session

@router.post("/sessions/{session_id}/meter-values", response_model=MeterValueResponse)
async def post_meter_values(
    session_id: uuid.UUID,
    meter_in: MeterValueCreate,
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(ChargingSession)
        .where(ChargingSession.id == session_id)
        .options(selectinload(ChargingSession.tariff))
    )
    res = await db.execute(stmt)
    session = res.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Cannot record meter values for inactive session")

    now = meter_in.timestamp or datetime.now(timezone.utc)
    meter_val = MeterValue(
        session_id=session.id,
        timestamp=now,
        energy_active_import_register=meter_in.energy_active_import_register,
        power_active_import=meter_in.power_active_import,
        current_offered=meter_in.current_offered,
        voltage=meter_in.voltage,
        soc_percentage=meter_in.soc_percentage,
    )
    db.add(meter_val)

    # Increment session kWh & recalculate live cost
    delta_wh = max(Decimal("0.00"), meter_in.energy_active_import_register - session.meter_start_wh)
    session.total_kwh = (delta_wh / Decimal("1000.00")).quantize(Decimal("0.0001"))
    energy_cost = session.total_kwh * session.tariff.price_per_kwh
    session.total_cost = (session.tariff.base_fee + energy_cost).quantize(Decimal("0.01"))

    await db.commit()
    await db.refresh(meter_val)
    return meter_val

@router.get("/sessions/{session_id}/meter-values", response_model=List[MeterValueResponse])
async def get_session_meter_values(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(MeterValue).where(MeterValue.session_id == session_id).order_by(MeterValue.timestamp)
    res = await db.execute(stmt)
    return res.scalars().all()

@router.post("/sessions/stop", response_model=ChargingSessionResponse)
async def stop_charging_session(
    stop_req: SessionStopRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(ChargingSession)
        .where(ChargingSession.id == stop_req.session_id)
        .options(
            selectinload(ChargingSession.tariff),
            selectinload(ChargingSession.connector),
        )
    )
    res = await db.execute(stmt)
    session = res.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Charging session not found")
    if session.status != "ACTIVE":
        raise HTTPException(status_code=400, detail=f"Session is already {session.status}")

    # Check authorization
    if current_user.role and current_user.role.name.upper() not in ["ADMIN", "STAFF"]:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        cust_id = c_res.scalar_one_or_none()
        if session.customer_id != cust_id:
            raise HTTPException(status_code=403, detail="Not authorized to stop this session")

    # Finalize calculations
    now = datetime.now(timezone.utc)
    session.end_time = now
    session.status = "COMPLETED"
    session.stop_reason = stop_req.stop_reason

    if stop_req.meter_stop_wh is not None:
        session.meter_stop_wh = stop_req.meter_stop_wh
        delta_wh = max(Decimal("0.00"), session.meter_stop_wh - session.meter_start_wh)
        session.total_kwh = (delta_wh / Decimal("1000.00")).quantize(Decimal("0.0001"))

    # Calculate final cost
    energy_cost = session.total_kwh * session.tariff.price_per_kwh
    session.total_cost = (session.tariff.base_fee + energy_cost).quantize(Decimal("0.01"))

    # Free up connector & charger
    if session.connector:
        session.connector.status = "Available"
        ch_res = await db.execute(select(Charger).where(Charger.id == session.connector.charger_id))
        charger = ch_res.scalar_one_or_none()
        if charger:
            charger.status = "Available"

    # Generate Invoice
    tax = (session.total_cost * Decimal("0.07")).quantize(Decimal("0.01"))
    total_with_tax = (session.total_cost + tax).quantize(Decimal("0.01"))
    
    invoice = Invoice(
        invoice_number=f"INV-{uuid.uuid4().hex[:8].upper()}",
        session_id=session.id,
        customer_id=session.customer_id,
        subtotal=session.total_cost,
        tax_amount=tax,
        total_amount=total_with_tax,
        status="UNPAID",
    )
    db.add(invoice)

    await db.commit()
    await db.refresh(session)
    return session

# --- Invoices & Payments ---
@router.get("/invoices", response_model=List[InvoiceResponse])
async def list_invoices(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Invoice).order_by(desc(Invoice.created_at))
    if current_user.role and current_user.role.name.upper() not in ["ADMIN", "STAFF"]:
        c_res = await db.execute(select(Customer.id).where(Customer.user_id == current_user.id))
        cust_id = c_res.scalar_one_or_none()
        if not cust_id:
            return []
        stmt = stmt.where(Invoice.customer_id == cust_id)
    res = await db.execute(stmt)
    return res.scalars().all()

@router.post("/payments", response_model=PaymentResponse)
async def process_payment(payment_in: PaymentCreate, db: AsyncSession = Depends(get_db)):
    inv_res = await db.execute(select(Invoice).where(Invoice.id == payment_in.invoice_id))
    invoice = inv_res.scalar_one_or_none()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.status == "PAID":
        raise HTTPException(status_code=400, detail="Invoice is already paid")

    payment = Payment(
        invoice_id=invoice.id,
        amount=invoice.total_amount,
        payment_method=payment_in.payment_method,
        status="COMPLETED",
    )
    db.add(payment)
    await db.flush()

    transaction = Transaction(
        payment_id=payment.id,
        gateway_reference=f"TXN-{uuid.uuid4().hex[:12].upper()}",
        amount=payment.amount,
        status="SUCCESS",
        metadata_json={"processor": "Simulated Gateway", "time": datetime.now(timezone.utc).isoformat()},
    )
    db.add(transaction)
    invoice.status = "PAID"

    await db.commit()
    await db.refresh(payment)
    return payment
