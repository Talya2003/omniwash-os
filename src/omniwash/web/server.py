"""FastAPI REST and WebSocket server for the OmniWash control dashboard."""

import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from omniwash.core import CycleStorage, MachineState, MasterOrchestrator
from omniwash.hal import ArmPose
from omniwash.stages import ColorFamily, FabricType, GarmentInput, StainType

STATIC_DIR = Path(__file__).with_name("static")

SCENARIOS: dict[str, GarmentInput] = {
    "silk-oil": GarmentInput(
        rfid_tag="RFID-SILK-01",
        weight_kg=1.2,
        fabric=FabricType.SILK,
        color=ColorFamily.LIGHT,
        delicate_probability=0.82,
        optical_confidence=0.97,
        stain=StainType.OIL,
        stain_x_mm=620.0,
        stain_y_mm=410.0,
    ),
    "heavy-denim": GarmentInput(
        rfid_tag="RFID-JEANS-01",
        weight_kg=5.8,
        fabric=FabricType.COTTON,
        color=ColorFamily.DARK,
        delicate_probability=0.05,
        optical_confidence=0.96,
        stain=StainType.GRASS,
        stain_x_mm=510.0,
        stain_y_mm=480.0,
    ),
}

app = FastAPI(title="OmniWash OS", version="2.0.0")
orchestrator = MasterOrchestrator()
storage = CycleStorage()
active_scenario: str | None = None


def telemetry_payload() -> dict[str, object]:
    arm_pose: ArmPose = getattr(orchestrator.arm, "_pose", ArmPose(500, 500, 100, 0, False))
    return {
        "state": orchestrator.state.value,
        "active_scenario": active_scenario,
        "sensors": {
            "weight_kg": 1.2,
            "temperature_c": 38.0,
            "humidity_percent": 61.0,
            "turbidity_ntu": 85.0,
        },
        "arm": {
            "x_mm": arm_pose.x_mm,
            "y_mm": arm_pose.y_mm,
            "z_mm": arm_pose.z_mm,
            "wrist_deg": arm_pose.wrist_deg,
            "gripper_closed": arm_pose.gripper_closed,
        },
    }


async def run_scenario(scenario: str, resume: bool = False) -> dict[str, object]:
    global active_scenario
    if scenario not in SCENARIOS:
        return {"error": "Unknown scenario", "scenario": scenario}

    garment = SCENARIOS[scenario]
    active_scenario = scenario
    if resume:
        record = storage.latest_incomplete_cycle()
        if record is not None:
            orchestrator.state = MachineState(record.state)

    storage.save_cycle(
        garment_rfid=garment.rfid_tag,
        state="WASHING",
        lane="pending",
        completed_states=("SORTING", "PRE_TREATMENT"),
        emergency_stopped=False,
    )

    result = await orchestrator.run(garment)
    storage.save_cycle(
        garment_rfid=garment.rfid_tag,
        state=result.state.value,
        lane=result.sort_lane,
        completed_states=tuple(state.value for state in result.completed_states),
        emergency_stopped=result.emergency_stopped,
    )
    active_scenario = None
    return {
        "scenario": scenario,
        "resume": resume,
        "state": result.state.value,
        "lane": result.sort_lane,
        "emergency_stopped": result.emergency_stopped,
    }


@app.get("/")
async def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/status")
async def status() -> dict[str, object]:
    return telemetry_payload()


@app.get("/api/history")
async def history() -> dict[str, object]:
    records = storage.history()
    return {
        "cycles": [
            {
                "id": record.id,
                "rfid": record.garment_rfid,
                "state": record.state,
                "lane": record.lane,
                "completed_states": list(record.completed_states),
                "emergency_stopped": record.emergency_stopped,
            }
            for record in records
        ]
    }


@app.post("/api/scenarios/{scenario}")
async def start_scenario(scenario: str, resume: bool = False) -> dict[str, object]:
    if scenario not in SCENARIOS:
        return {"error": "Unknown scenario", "scenario": scenario}
    asyncio.create_task(run_scenario(scenario, resume=resume))
    return {"accepted": True, "scenario": scenario, "resume": resume, "task": "started"}


@app.post("/api/emergency-stop")
async def emergency_stop() -> dict[str, object]:
    await orchestrator.emergency_stop()
    return {"accepted": True, "state": orchestrator.state.value}


@app.websocket("/ws/telemetry")
async def telemetry(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            await websocket.send_json(telemetry_payload())
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        return
