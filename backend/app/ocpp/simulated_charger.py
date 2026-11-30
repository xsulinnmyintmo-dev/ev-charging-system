import asyncio
import json
import logging
import uuid
import websockets

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OCPPSimulator")

class OCPPSimulator:
    def __init__(self, server_url: str, charger_code: str, rfid_tag: str):
        self.server_url = f"{server_url}/{charger_code}"
        self.charger_code = charger_code
        self.rfid_tag = rfid_tag
        self.ws = None
        self.transaction_id = None
        self.current_meter_wh = 0

    async def connect(self):
        logger.info(f"Connecting to OCPP CSMS at {self.server_url}...")
        self.ws = await websockets.connect(
            self.server_url,
            subprotocols=["ocpp1.6"]
        )
        logger.info(f"Connected to Central System as {self.charger_code}")

    async def send_call(self, action: str, payload: dict) -> dict:
        msg_id = str(uuid.uuid4())
        frame = [2, msg_id, action, payload]
        await self.ws.send(json.dumps(frame))
        logger.info(f">> Sent {action}: {payload}")
        
        response_raw = await self.ws.recv()
        response = json.loads(response_raw)
        logger.info(f"<< Received Response for {action}: {response[2]}")
        return response[2]

    async def run_simulation(self):
        await self.connect()

        # 1. BootNotification
        logger.info("\n--- 1. Sending BootNotification ---")
        boot_res = await self.send_call("BootNotification", {
            "chargePointVendor": "ABB",
            "chargePointModel": "Terra 184",
            "chargePointSerialNumber": "ABB-T184-998811",
            "firmwareVersion": "1.4.2"
        })
        assert boot_res["status"] == "Accepted"

        # 2. Heartbeat
        logger.info("\n--- 2. Sending Heartbeat ---")
        await self.send_call("Heartbeat", {})

        # 3. StatusNotification: Preparing (Cable plugged in)
        logger.info("\n--- 3. StatusNotification: Preparing ---")
        await self.send_call("StatusNotification", {
            "connectorId": 1,
            "errorCode": "NoError",
            "status": "Preparing"
        })

        # 4. Authorize via RFID Tag
        logger.info(f"\n--- 4. Authorize with RFID Tag {self.rfid_tag} ---")
        auth_res = await self.send_call("Authorize", {
            "idTag": self.rfid_tag
        })
        assert auth_res["idTagInfo"]["status"] == "Accepted"

        # 5. StartTransaction
        logger.info("\n--- 5. StartTransaction ---")
        start_res = await self.send_call("StartTransaction", {
            "connectorId": 1,
            "idTag": self.rfid_tag,
            "meterStart": self.current_meter_wh,
            "timestamp": "2026-11-27T15:30:00Z"
        })
        self.transaction_id = start_res["transactionId"]
        logger.info(f"Transaction Started successfully with ID: {self.transaction_id}")

        # StatusNotification: Charging
        await self.send_call("StatusNotification", {
            "connectorId": 1,
            "errorCode": "NoError",
            "status": "Charging"
        })

        # 6. Stream Periodic MeterValues (Telemetry)
        logger.info("\n--- 6. Streaming Live MeterValues Telemetry ---")
        for i in range(1, 4):
            await asyncio.sleep(1)
            self.current_meter_wh += 10000  # +10 kWh per tick
            soc = 20 + (i * 20)  # 40%, 60%, 80%
            await self.send_call("MeterValues", {
                "connectorId": 1,
                "transactionId": self.transaction_id,
                "meterValue": [{
                    "timestamp": "2026-11-27T15:31:00Z",
                    "sampledValue": [
                        {"value": str(self.current_meter_wh), "measurand": "Energy.Active.Import.Register", "unit": "Wh"},
                        {"value": "120.00", "measurand": "Power.Active.Import", "unit": "kW"},
                        {"value": str(soc), "measurand": "SoC", "unit": "Percent"}
                    ]
                }]
            })

        # 7. StopTransaction
        logger.info("\n--- 7. StopTransaction ---")
        await self.send_call("StopTransaction", {
            "transactionId": self.transaction_id,
            "idTag": self.rfid_tag,
            "meterStop": self.current_meter_wh,
            "timestamp": "2026-11-27T15:35:00Z",
            "reason": "EVDisconnected"
        })

        # 8. StatusNotification: Available
        logger.info("\n--- 8. StatusNotification: Available ---")
        await self.send_call("StatusNotification", {
            "connectorId": 1,
            "errorCode": "NoError",
            "status": "Available"
        })

        logger.info("\n=== OCPP 1.6-J Charge Point Simulation Completed Successfully! ===")
        await self.ws.close()

if __name__ == "__main__":
    sim = OCPPSimulator(
        server_url="ws://127.0.0.1:8000/ws/ocpp",
        charger_code="CP-001",
        rfid_tag="RFID-998811"
    )
    asyncio.run(sim.run_simulation())
