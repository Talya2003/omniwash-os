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
    "lost-sock-keys": GarmentInput(
        rfid_tag="RFID-LOST-01",
        weight_kg=0.1,
        fabric=FabricType.UNKNOWN,
        color=ColorFamily.UNKNOWN,
        delicate_probability=0.0,
        optical_confidence=0.0,
    ),
}

app = FastAPI(title="OmniWash OS", version="3.0.0")
orchestrator = MasterOrchestrator()
storage = CycleStorage()
active_scenario: str | None = None


def telemetry_payload() -> dict[str, object]:
    arm_pose: ArmPose = getattr(orchestrator.arm, "_pose", ArmPose(500, 500, 100, 0, False))

    return {
        "state": orchestrator.state.value,
        "active_scenario": active_scenario,
        "digital_twin": {
            "rpm": 850.0 if orchestrator.state.value == "WASHING" else 0.0,
            "water_level_percent": 72.0
            if orchestrator.state.value in {"WASHING", "PRE_TREATMENT"}
            else 25.0,
            "jets_active": orchestrator.state.value == "PRE_TREATMENT",
            "steam_active": False,
            "drying": False,
            "fold_pose_index": 0,
        },
        "sensors": {
            "weight_kg": 1.2,
            "temperature_c": 110.0 if False else 38.0,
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
        "vision": {
            "alert": active_scenario == "lost-sock-keys",
            "foreign_object": "keys + coin" if active_scenario == "lost-sock-keys" else None,
            "single_sock": "sock-blue-right" if active_scenario == "lost-sock-keys" else None,
        },
        "maintenance": {
            "detergent_percent": 12.0 if active_scenario == "lost-sock-keys" else 68.0,
            "softener_percent": 9.0 if active_scenario == "lost-sock-keys" else 74.0,
            "lint_filter_percent": 18.0 if active_scenario == "lost-sock-keys" else 82.0,
            "drum_bearing_wear_percent": 82.0 if active_scenario == "lost-sock-keys" else 34.0,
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

    if scenario == "lost-sock-keys":
        await orchestrator.emergency_stop()
        storage.save_cycle(
            garment_rfid=garment.rfid_tag,
            state="EMERGENCY_STOP",
            lane="vision-extraction-hold",
            completed_states=("SORTING",),
            emergency_stopped=True,
        )
        return {
            "scenario": scenario,
            "resume": resume,
            "state": "EMERGENCY_STOP",
            "lane": "vision-extraction-hold",
            "emergency_stopped": True,
        }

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
    if scenario == "lost-sock-keys":
        return await run_scenario(scenario, resume=resume)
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
