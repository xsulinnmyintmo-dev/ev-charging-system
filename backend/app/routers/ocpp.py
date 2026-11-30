import json
import logging
import uuid
import random
from typing import Dict, Any
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from app.database.connection import AsyncSessionLocal
from app.models.station import Charger, Connector, ChargerEvent
from app.models.customer import Customer
from app.models.session import ChargingSession, MeterValue
from app.models.billing import Tariff

logger = logging.getLogger("ocpp")
router = APIRouter(tags=["OCPP 1.6-J Central System"])

# Active charger websocket connections: charger_code -> WebSocket
active_chargers: Dict[str, WebSocket] = {}

# In-memory mapping of active OCPP transactionId -> session UUID
active_transactions: Dict[int, uuid.UUID] = {}

@router.websocket("/ws/ocpp/{charger_code}")
async def ocpp_websocket_endpoint(websocket: WebSocket, charger_code: str):
    await websocket.accept(subprotocol="ocpp1.6")
    active_chargers[charger_code] = websocket
    logger.info(f"Charger connected via OCPP 1.6-J: {charger_code}")

    # Mark charger as Online
    async with AsyncSessionLocal() as session:
        await session.execute(
            update(Charger)
            .where(Charger.charger_code == charger_code)
            .values(last_heartbeat=datetime.now(timezone.utc))
        )
        await session.commit()

    try:
        while True:
            raw_data = await websocket.receive_text()
            try:
                message = json.loads(raw_data)
                # OCPP 1.6-J Frame: [messageTypeId, uniqueId, action, payload]
                msg_type = message[0]
                msg_id = message[1]

                if msg_type == 2:  # CALL
                    action = message[2]
                    payload = message[3]
                    response_payload = await handle_ocpp_call(charger_code, action, payload)
                    # Respond with CALLRESULT (messageType: 3)
                    await websocket.send_text(json.dumps([3, msg_id, response_payload]))

                elif msg_type == 3:  # CALLRESULT
                    logger.info(f"Received CALLRESULT from {charger_code} for msg {msg_id}: {message[2]}")

            except Exception as e:
                logger.error(f"Error processing OCPP message from {charger_code}: {e}")
                err_msg_id = msg_id if 'msg_id' in locals() else "0"
                await websocket.send_text(json.dumps([4, err_msg_id, "InternalError", str(e), {}]))

    except WebSocketDisconnect:
        logger.info(f"Charger disconnected: {charger_code}")
        active_chargers.pop(charger_code, None)
        async with AsyncSessionLocal() as session:
            await session.execute(
                update(Charger).where(Charger.charger_code == charger_code).values(status="Offline")
            )
            await session.commit()

async def handle_ocpp_call(charger_code: str, action: str, payload: dict) -> dict:
    async with AsyncSessionLocal() as session:
        # Update heartbeat timestamp
        await session.execute(
            update(Charger)
            .where(Charger.charger_code == charger_code)
            .values(last_heartbeat=datetime.now(timezone.utc))
        )

        # 1. BootNotification
        if action == "BootNotification":
            charger_vendor = payload.get("chargePointVendor", "Generic")
            charger_model = payload.get("chargePointModel", "GenericModel")
            
            # Log event
            ch_res = await session.execute(select(Charger).where(Charger.charger_code == charger_code))
            ch = ch_res.scalar_one_or_none()
            if ch:
                evt = ChargerEvent(
                    charger_id=ch.id,
                    event_type="BootNotification",
                    severity="INFO",
                    message=f"Charger booted. Vendor: {charger_vendor}, Model: {charger_model}",
                )
                session.add(evt)
                ch.status = "Available"
                await session.commit()

            return {
                "status": "Accepted",
                "currentTime": datetime.now(timezone.utc).isoformat(),
                "interval": 60,
            }

        # 2. Heartbeat
        elif action == "Heartbeat":
            return {
                "currentTime": datetime.now(timezone.utc).isoformat()
            }

        # 3. StatusNotification
        elif action == "StatusNotification":
            status_val = payload.get("status", "Available")
            connector_index = payload.get("connectorId", 0)
            error_code = payload.get("errorCode", "NoError")

            ch_res = await session.execute(select(Charger).where(Charger.charger_code == charger_code))
            charger = ch_res.scalar_one_or_none()
            if charger:
                if connector_index == 0:
                    charger.status = status_val
                else:
                    await session.execute(
                        update(Connector)
                        .where((Connector.charger_id == charger.id) & (Connector.connector_index == connector_index))
                        .values(status=status_val)
                    )
                # Event log
                evt = ChargerEvent(
                    charger_id=charger.id,
                    event_type="StatusNotification",
                    severity="INFO" if error_code == "NoError" else "ERROR",
                    message=f"Connector {connector_index} status changed to {status_val} (Error: {error_code})",
                )
                session.add(evt)
                await session.commit()
            return {}

        # 4. Authorize
        elif action == "Authorize":
            id_tag = payload.get("idTag", "")
            cust_res = await session.execute(select(Customer).where(Customer.rfid_tag == id_tag))
            customer = cust_res.scalar_one_or_none()
            auth_status = "Accepted" if customer else "Invalid"

            return {
                "idTagInfo": {
                    "status": auth_status,
                    "expiryDate": datetime.now(timezone.utc).isoformat(),
                    "parentIdTag": "SYSTEM"
                }
            }

        # 5. StartTransaction
        elif action == "StartTransaction":
            connector_index = payload.get("connectorId", 1)
            id_tag = payload.get("idTag", "")
            meter_start = Decimal(str(payload.get("meterStart", 0)))
            tx_id = random.randint(100000, 999999)

            # Resolve customer
            cust_res = await session.execute(select(Customer).where(Customer.rfid_tag == id_tag).options(selectinload(Customer.vehicles)))
            customer = cust_res.scalar_one_or_none()
            
            # Resolve charger and connector
            ch_res = await session.execute(select(Charger).where(Charger.charger_code == charger_code).options(selectinload(Charger.connectors)))
            charger = ch_res.scalar_one_or_none()

            tariff_res = await session.execute(select(Tariff).where(Tariff.is_active == True).limit(1))
            tariff = tariff_res.scalar_one_or_none()

            if customer and charger and tariff:
                conn = next((c for c in charger.connectors if c.connector_index == connector_index), None)
                veh = customer.vehicles[0] if customer.vehicles else None
                
                if conn and veh:
                    conn.status = "Charging"
                    charger.status = "Charging"
                    new_session = ChargingSession(
                        session_code=f"SES-OCPP-{uuid.uuid4().hex[:6].upper()}",
                        customer_id=customer.id,
                        vehicle_id=veh.id,
                        connector_id=conn.id,
                        tariff_id=tariff.id,
                        transaction_id=tx_id,
                        start_time=datetime.now(timezone.utc),
                        meter_start_wh=meter_start,
                        total_kwh=Decimal("0.0000"),
                        total_cost=tariff.base_fee,
                        status="ACTIVE",
                    )
                    session.add(new_session)
                    await session.commit()
                    active_transactions[tx_id] = new_session.id

            return {
                "transactionId": tx_id,
                "idTagInfo": {"status": "Accepted" if customer else "Invalid"}
            }

        # 6. MeterValues
        elif action == "MeterValues":
            tx_id = payload.get("transactionId")
            meter_values_list = payload.get("meterValue", [])
            
            if tx_id:
                s_res = await session.execute(
                    select(ChargingSession)
                    .where(ChargingSession.transaction_id == tx_id)
                    .options(selectinload(ChargingSession.tariff))
                )
                cs = s_res.scalar_one_or_none()
                if cs and cs.status == "ACTIVE":
                    for mv in meter_values_list:
                        sampled_values = mv.get("sampledValue", [])
                        energy_wh = Decimal("0.00")
                        power_kw = None
                        soc = None
                        
                        for sv in sampled_values:
                            measurand = sv.get("measurand", "Energy.Active.Import.Register")
                            val = Decimal(str(sv.get("value", 0)))
                            if measurand == "Energy.Active.Import.Register":
                                energy_wh = val
                            elif measurand == "Power.Active.Import":
                                power_kw = val
                            elif measurand == "SoC":
                                soc = val

                        meter_entry = MeterValue(
                            session_id=cs.id,
                            timestamp=datetime.now(timezone.utc),
                            energy_active_import_register=energy_wh,
                            power_active_import=power_kw,
                            soc_percentage=soc,
                        )
                        session.add(meter_entry)

                        delta_wh = max(Decimal("0.00"), energy_wh - cs.meter_start_wh)
                        cs.total_kwh = (delta_wh / Decimal("1000.00")).quantize(Decimal("0.0001"))
                        energy_cost = cs.total_kwh * cs.tariff.price_per_kwh
                        cs.total_cost = (cs.tariff.base_fee + energy_cost).quantize(Decimal("0.01"))

                    await session.commit()
            return {}

        # 7. StopTransaction
        elif action == "StopTransaction":
            tx_id = payload.get("transactionId")
            meter_stop = Decimal(str(payload.get("meterStop", 0)))
            reason = payload.get("reason", "Local")

            if tx_id:
                s_res = await session.execute(
                    select(ChargingSession)
                    .where(ChargingSession.transaction_id == tx_id)
                    .options(selectinload(ChargingSession.tariff), selectinload(ChargingSession.connector))
                )
                cs = s_res.scalar_one_or_none()
                if cs and cs.status == "ACTIVE":
                    cs.end_time = datetime.now(timezone.utc)
                    cs.status = "COMPLETED"
                    cs.stop_reason = reason
                    cs.meter_stop_wh = meter_stop
                    
                    delta_wh = max(Decimal("0.00"), meter_stop - cs.meter_start_wh)
                    cs.total_kwh = (delta_wh / Decimal("1000.00")).quantize(Decimal("0.0001"))
                    energy_cost = cs.total_kwh * cs.tariff.price_per_kwh
                    cs.total_cost = (cs.tariff.base_fee + energy_cost).quantize(Decimal("0.01"))

                    if cs.connector:
                        cs.connector.status = "Available"
                        ch_res = await session.execute(select(Charger).where(Charger.id == cs.connector.charger_id))
                        ch = ch_res.scalar_one_or_none()
                        if ch:
                            ch.status = "Available"

                    await session.commit()
                    active_transactions.pop(tx_id, None)

            return {
                "idTagInfo": {"status": "Accepted"}
            }

        await session.commit()
        return {}

# Remote Commands via WebSocket
async def send_remote_start(charger_code: str, id_tag: str, connector_id: int = 1) -> bool:
    ws = active_chargers.get(charger_code)
    if not ws:
        return False
    msg_id = str(uuid.uuid4())
    msg = [2, msg_id, "RemoteStartTransaction", {"connectorId": connector_id, "idTag": id_tag}]
    await ws.send_text(json.dumps(msg))
    return True

async def send_remote_stop(charger_code: str, transaction_id: int) -> bool:
    ws = active_chargers.get(charger_code)
    if not ws:
        return False
    msg_id = str(uuid.uuid4())
    msg = [2, msg_id, "RemoteStopTransaction", {"transactionId": transaction_id}]
    await ws.send_text(json.dumps(msg))
    return True
