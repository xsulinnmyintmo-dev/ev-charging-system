import asyncio
import uuid
from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.core.security import get_password_hash
from app.models import (
    Role,
    User,
    Customer,
    Vehicle,
    Station,
    Charger,
    Connector,
    Tariff,
    ChargingSession,
    Invoice,
)

async def seed():
    async with AsyncSessionLocal() as session:
        # Check if already seeded
        res = await session.execute(select(Role))
        if res.scalars().first():
            print("Database already contains data, skipping seed.")
            return

        # 1. Seed Roles
        admin_role = Role(id=uuid.uuid4(), name="ADMIN", description="System Administrator")
        staff_role = Role(id=uuid.uuid4(), name="STAFF", description="Operations & Maintenance Staff")
        customer_role = Role(id=uuid.uuid4(), name="CUSTOMER", description="EV Driver / Customer")
        session.add_all([admin_role, staff_role, customer_role])
        await session.flush()

        # 2. Seed Admin & Staff Users
        admin_user = User(
            id=uuid.uuid4(),
            email="admin@voltcharge.com",
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            phone="+1 555-010-0001",
            is_active=True,
            role_id=admin_role.id,
        )
        staff_user = User(
            id=uuid.uuid4(),
            email="staff@voltcharge.com",
            hashed_password=get_password_hash("staff123"),
            full_name="Field Operations Staff",
            phone="+1 555-010-0002",
            is_active=True,
            role_id=staff_role.id,
        )
        customer_user = User(
            id=uuid.uuid4(),
            email="driver@voltcharge.com",
            hashed_password=get_password_hash("driver123"),
            full_name="Alex Johnson",
            phone="+1 555-019-2831",
            is_active=True,
            role_id=customer_role.id,
        )
        session.add_all([admin_user, staff_user, customer_user])
        await session.flush()

        # 3. Seed Customer Profile
        customer = Customer(
            id=uuid.uuid4(),
            user_id=customer_user.id,
            customer_code="CUST-A19F82",
            rfid_tag="RFID-998811",
            account_balance=Decimal("75.50"),
        )
        session.add(customer)
        await session.flush()

        # 4. Seed Customer Vehicle
        vehicle = Vehicle(
            id=uuid.uuid4(),
            customer_id=customer.id,
            brand="Tesla",
            model="Model 3 Long Range",
            license_plate="EV-8899",
            vin="5YJ3E1EB8LF882910",
            battery_capacity_kwh=Decimal("78.10"),
            connector_type="CCS2",
        )
        session.add(vehicle)
        await session.flush()

        # 5. Seed Tariffs
        standard_tariff = Tariff(
            id=uuid.uuid4(),
            name="Standard DC Fast Charging",
            description="Default commercial rate for high-speed charging",
            base_fee=Decimal("1.50"),
            price_per_kwh=Decimal("0.3500"),
            idle_fee_per_min=Decimal("0.20"),
            is_active=True,
        )
        session.add(standard_tariff)
        await session.flush()

        # 6. Seed Stations & Chargers
        station1 = Station(
            id=uuid.uuid4(),
            station_code="STN-001",
            name="Downtown Supercharger Hub",
            address="100 Main St, Metropolis",
            latitude=Decimal("37.774929"),
            longitude=Decimal("-122.419416"),
            max_power_kw=Decimal("350.00"),
            status="ACTIVE",
        )
        station2 = Station(
            id=uuid.uuid4(),
            station_code="STN-002",
            name="Westside Highway Rest Stop",
            address="500 Interstate 10, West District",
            latitude=Decimal("37.804400"),
            longitude=Decimal("-122.271100"),
            max_power_kw=Decimal("240.00"),
            status="ACTIVE",
        )
        session.add_all([station1, station2])
        await session.flush()

        charger1 = Charger(
            id=uuid.uuid4(),
            station_id=station1.id,
            charger_code="CP-001",
            name="Terra 184 High-Power",
            manufacturer="ABB",
            model="Terra 184",
            serial_number="ABB-T184-998811",
            status="Available",
            ocpp_protocol="ocpp1.6",
            last_heartbeat=datetime.now(timezone.utc),
        )
        charger2 = Charger(
            id=uuid.uuid4(),
            station_id=station1.id,
            charger_code="CP-002",
            name="Alpitronic Hypercharger HYC300",
            manufacturer="Alpitronic",
            model="HYC300",
            serial_number="ALP-HYC-774422",
            status="Charging",
            ocpp_protocol="ocpp1.6",
            last_heartbeat=datetime.now(timezone.utc),
        )
        session.add_all([charger1, charger2])
        await session.flush()

        conn1 = Connector(
            id=uuid.uuid4(),
            charger_id=charger1.id,
            connector_index=1,
            connector_type="CCS2",
            max_power_kw=Decimal("180.00"),
            max_voltage=Decimal("920.00"),
            max_current=Decimal("200.00"),
            status="Available",
        )
        conn2 = Connector(
            id=uuid.uuid4(),
            charger_id=charger1.id,
            connector_index=2,
            connector_type="CHAdeMO",
            max_power_kw=Decimal("60.00"),
            max_voltage=Decimal("500.00"),
            max_current=Decimal("125.00"),
            status="Available",
        )
        conn3 = Connector(
            id=uuid.uuid4(),
            charger_id=charger2.id,
            connector_index=1,
            connector_type="CCS2",
            max_power_kw=Decimal("300.00"),
            max_voltage=Decimal("1000.00"),
            max_current=Decimal("300.00"),
            status="Charging",
        )
        session.add_all([conn1, conn2, conn3])
        await session.flush()

        # 7. Seed Initial Active & Completed Sessions
        session1 = ChargingSession(
            id=uuid.uuid4(),
            session_code="SES-99A8B7C1",
            customer_id=customer.id,
            vehicle_id=vehicle.id,
            connector_id=conn3.id,
            tariff_id=standard_tariff.id,
            transaction_id=1001,
            start_time=datetime.now(timezone.utc),
            meter_start_wh=Decimal("0.00"),
            total_kwh=Decimal("34.5000"),
            total_cost=Decimal("13.58"),
            status="ACTIVE",
        )
        session.add(session1)
        await session.flush()

        # Completed session with invoice
        session2 = ChargingSession(
            id=uuid.uuid4(),
            session_code="SES-11223344",
            customer_id=customer.id,
            vehicle_id=vehicle.id,
            connector_id=conn1.id,
            tariff_id=standard_tariff.id,
            transaction_id=1000,
            start_time=datetime.now(timezone.utc),
            end_time=datetime.now(timezone.utc),
            meter_start_wh=Decimal("0.00"),
            meter_stop_wh=Decimal("58200.00"),
            total_kwh=Decimal("58.2000"),
            total_cost=Decimal("21.87"),
            status="COMPLETED",
            stop_reason="EVDisconnected",
        )
        session.add(session2)
        await session.flush()

        invoice = Invoice(
            id=uuid.uuid4(),
            invoice_number="INV-A92B3C",
            session_id=session2.id,
            customer_id=customer.id,
            subtotal=Decimal("21.87"),
            tax_amount=Decimal("1.53"),
            total_amount=Decimal("23.40"),
            status="PAID",
        )
        session.add(invoice)

        await session.commit()
        print("Database seed completed successfully with Admin, Staff, Customer, Stations, and Sessions!")

if __name__ == "__main__":
    asyncio.run(seed())
