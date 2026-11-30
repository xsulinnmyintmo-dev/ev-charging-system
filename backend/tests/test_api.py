import pytest
import httpx
import uuid
from decimal import Decimal
from app.main import app

@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def admin_token(client):
    res = await client.post("/api/v1/auth/login", json={"email": "admin@voltcharge.com", "password": "admin123"})
    assert res.status_code == 200
    return res.json()["access_token"]

@pytest.fixture
async def driver_token(client):
    res = await client.post("/api/v1/auth/login", json={"email": "driver@voltcharge.com", "password": "driver123"})
    assert res.status_code == 200
    return res.json()["access_token"]

# 1. System Health
@pytest.mark.asyncio
async def test_health_check(client):
    res = await client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "EV Charging" in data["project"]

# 2. Authentication & Security
@pytest.mark.asyncio
async def test_auth_login_invalid(client):
    res = await client.post("/api/v1/auth/login", json={"email": "admin@voltcharge.com", "password": "wrong_password"})
    assert res.status_code == 401

@pytest.mark.asyncio
async def test_auth_me_profile(client, admin_token):
    res = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    assert res.json()["email"] == "admin@voltcharge.com"
    assert res.json()["role"]["name"] == "ADMIN"

# 3. RBAC Enforcement
@pytest.mark.asyncio
async def test_rbac_restrictions(client, driver_token, admin_token):
    # Customer cannot access /auth/users
    res_cust = await client.get("/api/v1/auth/users", headers={"Authorization": f"Bearer {driver_token}"})
    assert res_cust.status_code == 403

    # Admin can access /auth/users
    res_admin = await client.get("/api/v1/auth/users", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_admin.status_code == 200
    assert len(res_admin.json()) >= 2

# 4. Stations & Chargers
@pytest.mark.asyncio
async def test_stations_and_chargers(client):
    stn_res = await client.get("/api/v1/stations")
    assert stn_res.status_code == 200
    stations = stn_res.json()
    assert len(stations) >= 1
    assert "station_code" in stations[0]

    ch_res = await client.get("/api/v1/chargers")
    assert ch_res.status_code == 200
    chargers = ch_res.json()
    assert len(chargers) >= 1
    assert "status" in chargers[0]

# 5. Charging Session Lifecycle & Dynamic Billing
@pytest.mark.asyncio
async def test_session_lifecycle_and_billing(client, driver_token):
    headers = {"Authorization": f"Bearer {driver_token}"}
    
    # Get vehicles
    v_res = await client.get("/api/v1/vehicles", headers=headers)
    assert v_res.status_code == 200
    vehicles = v_res.json()
    assert len(vehicles) > 0
    vehicle_id = vehicles[0]["id"]

    # Get an available connector
    ch_res = await client.get("/api/v1/chargers")
    chargers = ch_res.json()
    connector_id = None
    for ch in chargers:
        for c in ch["connectors"]:
            if c["status"] == "Available":
                connector_id = c["id"]
                break
        if connector_id:
            break

    assert connector_id is not None, "At least one connector must be available"

    # Start session
    start_res = await client.post("/api/v1/sessions/start", json={
        "connector_id": connector_id,
        "vehicle_id": vehicle_id
    }, headers=headers)
    assert start_res.status_code == 200
    session_id = start_res.json()["id"]
    assert start_res.json()["status"] == "ACTIVE"

    # Post telemetry meter values (20,000 Wh = 20 kWh)
    mv_res = await client.post(f"/api/v1/sessions/{session_id}/meter-values", json={
        "session_id": session_id,
        "energy_active_import_register": "20000.00",
        "power_active_import": "60.00",
        "soc_percentage": "55.00"
    }, headers=headers)
    assert mv_res.status_code == 200

    # Stop session
    stop_res = await client.post("/api/v1/sessions/stop", json={
        "session_id": session_id,
        "meter_stop_wh": "20000.00",
        "stop_reason": "UnitTest"
    }, headers=headers)
    assert stop_res.status_code == 200
    stopped = stop_res.json()
    assert stopped["status"] == "COMPLETED"
    assert float(stopped["total_kwh"]) == 20.0
    assert float(stopped["total_cost"]) > 0

    # Verify generated invoice & make payment
    inv_res = await client.get("/api/v1/invoices", headers=headers)
    assert inv_res.status_code == 200
    invoices = inv_res.json()
    assert len(invoices) > 0
    latest_inv = invoices[0]

    pay_res = await client.post("/api/v1/payments", json={
        "invoice_id": latest_inv["id"],
        "payment_method": "SIMULATED_CARD"
    }, headers=headers)
    assert pay_res.status_code == 200
    assert pay_res.json()["status"] == "COMPLETED"

# 6. Analytics & Dashboard KPIs
@pytest.mark.asyncio
async def test_analytics_summary(client, admin_token):
    res = await client.get("/api/v1/analytics/summary", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    kpis = res.json()
    assert "total_stations" in kpis
    assert "total_chargers" in kpis
    assert "total_revenue" in kpis
    assert "total_energy_kwh" in kpis
