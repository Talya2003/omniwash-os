"""Live OmniWash OS demo covering HAL, sorting, and pre-wash stages."""

import asyncio

from omniwash.hal import (
    OpticalReading,
    VirtualDrumMotor,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualSteamValve,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)
from omniwash.stages import (
    ColorFamily,
    FabricType,
    GarmentInput,
    GarmentSorter,
    PreWashPlanner,
    StainType,
)


def banner(title: str) -> None:
    print(f"\n{'=' * 72}")
    print(title.center(72))
    print("=" * 72)


async def run_demo() -> None:
    banner("OmniWash OS — Live Stage 2 & 3 Demo")

    weight = VirtualWeightSensor(kilograms=2.4)
    turbidity = VirtualTurbiditySensor(ntu=85.0)
    humidity = VirtualHumiditySensor(percent=61.0)
    camera = VirtualOpticalCamera()
    camera.set_reading(
        OpticalReading(
            average_rgb=(210, 205, 190),
            dominant_fabric_hint="silk",
            delicate_probability=0.82,
            confidence=0.97,
        )
    )

    drum = VirtualDrumMotor()
    steam = VirtualSteamValve()
    await drum.set_target(850.0)
    await steam.set_target(18.0)

    weight_reading = await weight.read()
    turbidity_reading = await turbidity.read()
    humidity_reading = await humidity.read()
    optical_reading = await camera.read()
    drum_status = await drum.read_status()
    steam_status = await steam.read_status()

    print("\n[HAL Sensors]")
    print(f"  Weight:     {weight_reading.value:.2f} kg")
    print(f"  Turbidity:  {turbidity_reading.value:.1f} NTU")
    print(f"  Humidity:   {humidity_reading.value:.1f} % RH")
    print(
        "  Optical:    fabric="
        f"{optical_reading.value.dominant_fabric_hint}, "
        f"delicate={optical_reading.value.delicate_probability:.0%}, "
        f"confidence={optical_reading.value.confidence:.0%}"
    )

    print("\n[HAL Actuators]")
    print(f"  Drum motor:  {drum_status.current:.0f} RPM ({drum_status.health.value})")
    print(f"  Steam valve: {steam_status.current:.1f}% open ({steam_status.health.value})")

    garment = GarmentInput(
        rfid_tag="RFID-DEMO-001",
        weight_kg=weight_reading.value,
        fabric=FabricType.SILK,
        color=ColorFamily.LIGHT,
        delicate_probability=optical_reading.value.delicate_probability,
        optical_confidence=optical_reading.value.confidence,
        stain=StainType.OIL,
        stain_x_mm=620.0,
        stain_y_mm=410.0,
    )

    sort_result = GarmentSorter().sort(garment)
    stain_plan = PreWashPlanner().plan(garment)

    print("\n[Stage 1 — Garment Sorting]")
    print(f"  RFID:        {sort_result.rfid_tag}")
    print(f"  Lane:        {sort_result.lane.value}")
    print(f"  Delicate:    {'yes' if sort_result.delicate else 'no'}")
    print(f"  Confidence:  {sort_result.confidence:.0%}")
    print(f"  Reason:      {sort_result.reason}")

    print("\n[Stage 2 — Smart Pre-Treatment]")
    print(f"  Stain:       {stain_plan.stain.value}")
    print(f"  Detergent:   {stain_plan.detergent_ml:.1f} ml")
    print(f"  Stain agent: {stain_plan.stain_agent_ml:.1f} ml")
    print(f"  Water:       {stain_plan.water_ml:.1f} ml")
    print(f"  Temperature: {stain_plan.temperature_c:.1f} °C")
    print("  Jet targets:")
    for index, target in enumerate(stain_plan.jet_targets, start=1):
        print(
            f"    {index}: ({target.x_mm:.0f}, {target.y_mm:.0f}) mm — "
            f"{target.pressure_bar:.1f} bar / {target.duration_seconds:.1f}s"
        )

    await drum.stop()
    await steam.stop()
    print("\n[Safety] Actuators returned to safe stopped state.")
    banner("Demo Complete")


def main() -> None:
    asyncio.run(run_demo())


if __name__ == "__main__":
    main()
