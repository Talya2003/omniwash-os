"""Interactive OmniWash OS live dashboard and scenario runner."""

import argparse
import asyncio

from omniwash.core import MachineState, MasterOrchestrator
from omniwash.hal import (
    OpticalReading,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)
from omniwash.stages import (
    ColorFamily,
    FabricType,
    GarmentInput,
    StainType,
)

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
}


def banner(title: str) -> None:
    print("\n" + "=" * 76)
    print(title.center(76))
    print("=" * 76)


async def run_demo(scenario: str) -> None:
    garment, emergency = SCENARIOS[scenario]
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

    banner(f"OmniWash OS — {scenario.upper()} Scenario")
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

    orchestrator = MasterOrchestrator()
    if emergency:
        result = await orchestrator.run(garment, emergency=True)
        print("\n[Safety Override]")
        print("  ! EMERGENCY_STOP activated")
        print("  [x] Drum stopped  [x] Steam closed  [x] Folding arm homed")
    else:
        for state in states:
            print(f"  [{state.value}] running...")
        result = await orchestrator.run(garment)

    print("\n[Orchestrator Result]")
    print(f"  Final state: {result.state.value}")
    print(f"  Sort lane: {result.sort_lane}")
    print(f"  Fabric: {garment.fabric.value}")
    print(f"  Stain: {garment.stain.value}")
    print(f"  Emergency stopped: {'yes' if result.emergency_stopped else 'no'}")

    if result.state is MachineState.COMPLETED:
        print("  Cycle result: COMPLETED — garment ready for collection")
    banner("OmniWash Demo Complete")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an OmniWash OS live scenario")
    parser.add_argument(
        "--scenario",
        choices=("silk-oil", "heavy-denim", "emergency-stop"),
        default="silk-oil",
        help="Scenario to execute",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    asyncio.run(run_demo(args.scenario))


if __name__ == "__main__":
    main()
