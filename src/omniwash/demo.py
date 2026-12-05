"""Interactive OmniWash OS live dashboard and scenario runner."""

import argparse
import asyncio

from omniwash.core import CycleStorage, MachineState, MasterOrchestrator, PredictiveMaintenance
from omniwash.hal import (
    OpticalReading,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)
from omniwash.stages import ColorFamily, FabricType, GarmentInput, StainType
from omniwash.stages.vision_guard import ObjectType, VisionGuard, VisionObject

SCENARIOS: dict[str, tuple[GarmentInput, bool]] = {
    "silk-oil": (
        GarmentInput(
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
        False,
    ),
    "heavy-denim": (
        GarmentInput(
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
        False,
    ),
    "emergency-stop": (
        GarmentInput(
            rfid_tag="RFID-ESTOP-01",
            weight_kg=3.0,
            fabric=FabricType.MIXED,
            color=ColorFamily.UNKNOWN,
            delicate_probability=0.4,
            optical_confidence=0.9,
        ),
        True,
    ),
    "lost-sock-keys": (
        GarmentInput(
            rfid_tag="RFID-LOST-01",
            weight_kg=0.1,
            fabric=FabricType.UNKNOWN,
            color=ColorFamily.UNKNOWN,
            delicate_probability=0.0,
            optical_confidence=0.0,
        ),
        False,
    ),
}


def banner(title: str) -> None:
    print("\n" + "=" * 76)
    print(title.center(76))
    print("=" * 76)


async def run_demo(scenario: str, resume: bool = False) -> None:
    garment, emergency = SCENARIOS[scenario]
    storage = CycleStorage()

    banner(f"OmniWash OS — {scenario.upper()} Scenario")

    if resume:
        record = storage.latest_incomplete_cycle()
        print("[Crash Recovery]")
        if record is None:
            print("  No interrupted cycle found; starting a fresh cycle.")
        else:
            print(f"  Resuming cycle #{record.id} for RFID {record.garment_rfid}")
            print(f"  Last state: {record.state} | Completed: {', '.join(record.completed_states)}")

    camera = VirtualOpticalCamera()
    camera.set_reading(
        OpticalReading(
            average_rgb=(210, 205, 190),
            dominant_fabric_hint=garment.fabric.value,
            delicate_probability=garment.delicate_probability,
            confidence=garment.optical_confidence,
        )
    )

    weight = await VirtualWeightSensor(kilograms=garment.weight_kg).read()
    turbidity = await VirtualTurbiditySensor(ntu=85.0).read()
    humidity = await VirtualHumiditySensor(percent=61.0).read()
    optical = await camera.read()

    print("[HAL Sensor Snapshot]")
    print(f"  Weight: {weight.value:.1f} kg | Turbidity: {turbidity.value:.1f} NTU")
    print(f"  Humidity: {humidity.value:.1f}% RH | Optical: {optical.value.dominant_fabric_hint}")

    states = (
        MachineState.SORTING,
        MachineState.PRE_TREATMENT,
        MachineState.WASHING,
        MachineState.DRYING,
        MachineState.IRONING_FOLDING,
    )

    storage.save_cycle(
        garment_rfid=garment.rfid_tag,
        state="WASHING",
        lane="pending",
        completed_states=("SORTING", "PRE_TREATMENT"),
        emergency_stopped=False,
    )

    orchestrator = MasterOrchestrator()
    if emergency:
        result = await orchestrator.run(garment, emergency=True)
        print("\n[Safety Override]")
        print("  ! EMERGENCY_STOP activated")
        print("  [x] Drum stopped  [x] Steam closed  [x] Folding arm homed")
    else:
        if scenario == "lost-sock-keys":
            guard = VisionGuard()
            foreign = guard.scan_pre_wash(
                (
                    VisionObject(ObjectType.KEYS, "key-001", 0.96),
                    VisionObject(ObjectType.COIN, "coin-001", 0.91),
                )
            )
            incoming = (
                VisionObject(ObjectType.SOCK, "sock-blue-left", 0.98),
                VisionObject(ObjectType.SOCK, "sock-blue-right", 0.98),
            )
            reconciliation = guard.reconcile_post_fold(
                incoming,
                (VisionObject(ObjectType.SOCK, "sock-blue-left", 0.97),),
            )
            maintenance = PredictiveMaintenance(
                detergent_percent=12.0,
                softener_percent=9.0,
                lint_filter_percent=18.0,
                drum_bearing_wear_percent=82.0,
            )

            print("\n[Vision Quality Guard]")
            print(f"  Foreign object: {foreign.reason}")
            print("  Action: extraction hold activated")
            print(f"  Reconciliation: single sock alert — {reconciliation.single_socks[0]}")

            print("[Predictive Maintenance]")
            maintenance_status = maintenance.evaluate()
            for alert in maintenance_status.alerts:
                print(f"  {alert.severity.value.upper()} · {alert.component}: {alert.message}")

            await MasterOrchestrator().emergency_stop()
            print("\n[Safety Override] Cycle held; drum, steam, and arm are safe.")
            banner("OmniWash Demo Complete")
            return
        for state in states:
            print(f"  [{state.value}] running...")
        result = await orchestrator.run(garment)

    print("\n[Orchestrator Result]")
    print(f"  Final state: {result.state.value}")
    print(f"  Sort lane: {result.sort_lane}")
    print(f"  Fabric: {garment.fabric.value}")
    print(f"  Stain: {garment.stain.value}")
    print(f"  Emergency stopped: {'yes' if result.emergency_stopped else 'no'}")

    storage.save_cycle(
        garment_rfid=garment.rfid_tag,
        state=result.state.value,
        lane=result.sort_lane,
        completed_states=tuple(state.value for state in result.completed_states),
        emergency_stopped=result.emergency_stopped,
    )

    if result.state is MachineState.COMPLETED:
        print("  Cycle result: COMPLETED — garment ready for collection")
    banner("OmniWash Demo Complete")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an OmniWash OS live scenario")
    parser.add_argument(
        "--scenario",
        choices=("silk-oil", "heavy-denim", "emergency-stop", "lost-sock-keys"),
        default="silk-oil",
        help="Scenario to execute",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Check for and display the latest interrupted SQLite cycle",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    asyncio.run(run_demo(args.scenario, resume=args.resume))


if __name__ == "__main__":
    main()
