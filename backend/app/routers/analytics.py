from decimal import Decimal
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database.connection import get_db
from app.models.station import Station, Charger
from app.models.session import ChargingSession
from app.models.billing import Invoice
from app.models.customer import Customer
from app.core.deps import RoleChecker

router = APIRouter(prefix="/analytics", tags=["Dashboard & Analytics"])

@router.get("/summary", dependencies=[Depends(RoleChecker(["ADMIN", "STAFF"]))])
async def get_dashboard_summary(db: AsyncSession = Depends(get_db)):
    # 1. Total Stations
    st_res = await db.execute(select(func.count(Station.id)))
    total_stations = st_res.scalar_one()

    # 2. Total Chargers & Status breakdown
    ch_total = await db.execute(select(func.count(Charger.id)))
    total_chargers = ch_total.scalar_one()

    ch_avail = await db.execute(select(func.count(Charger.id)).where(Charger.status == "Available"))
    available_chargers = ch_avail.scalar_one()

    ch_active = await db.execute(select(func.count(Charger.id)).where(Charger.status == "Charging"))
    charging_chargers = ch_active.scalar_one()

    ch_offline = await db.execute(select(func.count(Charger.id)).where(Charger.status.in_(["Offline", "Faulted"])))
    offline_chargers = ch_offline.scalar_one()

    # 3. Charging Sessions & Energy
    sess_count = await db.execute(select(func.count(ChargingSession.id)))
    total_sessions = sess_count.scalar_one()

    energy_res = await db.execute(select(func.sum(ChargingSession.total_kwh)))
    total_energy_kwh = energy_res.scalar_one() or Decimal("0.00")

    # 4. Total Revenue
    rev_res = await db.execute(select(func.sum(Invoice.total_amount)).where(Invoice.status == "PAID"))
    total_revenue = rev_res.scalar_one() or Decimal("0.00")

    # 5. Total Registered Customers
    cust_res = await db.execute(select(func.count(Customer.id)))
    total_customers = cust_res.scalar_one()

    return {
        "total_stations": total_stations,
        "total_chargers": total_chargers,
        "available_chargers": available_chargers,
        "charging_chargers": charging_chargers,
        "offline_chargers": offline_chargers,
        "total_sessions": total_sessions,
        "total_energy_kwh": float(total_energy_kwh),
        "total_revenue": float(total_revenue),
        "total_customers": total_customers,
    }

@router.get("/revenue-trend", dependencies=[Depends(RoleChecker(["ADMIN", "STAFF"]))])
async def get_revenue_trend(db: AsyncSession = Depends(get_db)):
    # Aggregated sample data structure for Recharts
    return [
        {"day": "Mon", "revenue": 1420.50, "kwh": 3840},
        {"day": "Tue", "revenue": 1680.00, "kwh": 4510},
        {"day": "Wed", "revenue": 1950.25, "kwh": 5120},
        {"day": "Thu", "revenue": 1820.00, "kwh": 4890},
        {"day": "Fri", "revenue": 2410.75, "kwh": 6450},
        {"day": "Sat", "revenue": 3100.00, "kwh": 8200},
        {"day": "Sun", "revenue": 2850.50, "kwh": 7600},
    ]
