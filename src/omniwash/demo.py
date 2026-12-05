"""Live OmniWash OS demonstration covering the complete five-stage pipeline."""

import asyncio

from omniwash.hal import (
    OpticalReading,
    VirtualDrumMotor,
    VirtualFolderArm,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualSteamValve,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)
from omniwash.stages import (
    ColorFamily,
    FabricType,
    FinishingPlanner,
    FoldType,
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
    banner("OmniWash OS — Live Five-Stage Demo")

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
    arm = VirtualFolderArm()

    weight_reading = await weight.read()
    turbidity_reading = await turbidity.read()
    humidity_reading = await humidity.read()
    optical_reading = await camera.read()

    print("\n[HAL Sensor Snapshot]")
    print(f"  Weight:     {weight_reading.value:.2f} kg")
    print(f"  Turbidity:  {turbidity_reading.value:.1f} NTU")
    print(f"  Humidity:   {humidity_reading.value:.1f} % RH")
    print(
        "  Optical:    fabric="
        f"{optical_reading.value.dominant_fabric_hint}, "
        f"delicate={optical_reading.value.delicate_probability:.0%}, "
        f"confidence={optical_reading.value.confidence:.0%}"
    )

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

    print("\n[Stage 1 — Optical & RFID Sorting]")
    print(f"  RFID:        {sort_result.rfid_tag}")
    print(f"  Lane:        {sort_result.lane.value}")
    print(f"  Delicate:    {'yes' if sort_result.delicate else 'no'}")
    print(f"  Confidence:  {sort_result.confidence:.0%}")

    print("\n[Stage 2 — Pre-Wash & Stain Treatment]")
    print(f"  Stain:       {stain_plan.stain.value}")
    print(f"  Detergent:   {stain_plan.detergent_ml:.1f} ml")
    print(f"  Stain agent: {stain_plan.stain_agent_ml:.1f} ml")
    print(f"  Water:       {stain_plan.water_ml:.1f} ml")
    print("  Jet targets:")
    for index, target in enumerate(stain_plan.jet_targets, start=1):
        print(
            f"    {index}: ({target.x_mm:.0f}, {target.y_mm:.0f}) mm — "
            f"{target.pressure_bar:.1f} bar"
        )

    await drum.set_target(850.0)
    print("\n[Stage 3 — Adaptive Washing & Rinsing]")
    print("  Profile:     silk-delicate / low mechanical stress")
    print("  Drum RPM:    850")
    print("  Water temp:  30.0 °C / rinse turbidity target: 20 NTU")
    print(f"  Feedback:    {turbidity_reading.value:.1f} NTU")

    await drum.stop()
    print("\n[Stage 4 — Heat-Pump Precision Drying]")
    print("  PID target:  8.0 % RH / 38.0 °C fabric")
    print(f"  Feedback:    {humidity_reading.value:.1f} % RH")
    print("  Heat pump:   PID-controlled slow ramp")

    finishing = FinishingPlanner()
    ironing = finishing.plan_ironing(garment.fabric)
    fold = finishing.plan_folding(FoldType.DELICATE)
    await steam.set_target(ironing.roller_pressure_percent)

    print("\n[Stage 5 — Steam Ironing & Origami Folding]")
    print(f"  Steam temp:  {ironing.steam_temperature_c:.0f} °C")
    print(f"  Roller tension: {ironing.roller_tension_n:.0f} N")
    print(f"  Roller pressure: {ironing.roller_pressure_percent:.0f}%")

    for index, pose in enumerate(fold.poses, start=1):
        await arm.move_to(pose)
        print(
            f"  Fold pose {index}: ({pose.x_mm:.0f}, {pose.y_mm:.0f}, "
            f"{pose.z_mm:.0f}) mm, wrist={pose.wrist_deg:.0f}°, "
            f"gripper={'closed' if pose.gripper_closed else 'open'}"
        )

    await steam.stop()
    await arm.stop()
    print("\n[Safety] Drum, steam valve, and folding arm returned to safe states.")
    banner("Demo Complete")


def main() -> None:
    asyncio.run(run_demo())


if __name__ == "__main__":
    main()
