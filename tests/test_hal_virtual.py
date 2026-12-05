"""Unit tests for virtual HAL devices."""

import pytest

from omniwash.hal import (
    ArmPose,
    OpticalReading,
    VirtualDrumMotor,
    VirtualFolderArm,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualSteamValve,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)


@pytest.mark.asyncio
async def test_virtual_sensors_return_typed_readings() -> None:
    weight = VirtualWeightSensor(kilograms=4.25)
    turbidity = VirtualTurbiditySensor(ntu=123.5)
    humidity = VirtualHumiditySensor(percent=68.0)
    camera = VirtualOpticalCamera()

    weight_reading = await weight.read()
    turbidity_reading = await turbidity.read()
    humidity_reading = await humidity.read()
    optical_reading = await camera.read()

    assert weight_reading.value == 4.25
    assert turbidity_reading.value == 123.5
    assert humidity_reading.value == 68.0
    assert optical_reading.value.dominant_fabric_hint == "unknown"


@pytest.mark.asyncio
async def test_virtual_actuators_apply_targets_and_stop() -> None:
    drum = VirtualDrumMotor()
    valve = VirtualSteamValve()
    arm = VirtualFolderArm()

    await drum.set_target(1200.0)
    await valve.set_target(35.0)
    await arm.move_to(ArmPose(620.0, 430.0, 240.0, 45.0, True))

    assert (await drum.read_status()).current == 1200.0
    assert (await valve.read_status()).current == 35.0
    assert (await arm.read_pose()).gripper_closed is True

    await drum.stop()
    await valve.stop()
    await arm.stop()

    assert (await drum.read_status()).current == 0.0
    assert (await valve.read_status()).current == 0.0
    assert (await arm.read_pose()).gripper_closed is False


@pytest.mark.asyncio
async def test_virtual_camera_and_limits_reject_invalid_values() -> None:
    camera = VirtualOpticalCamera()
    camera.set_reading(
        OpticalReading(
            average_rgb=(20, 80, 180),
            dominant_fabric_hint="cotton",
            delicate_probability=0.2,
            confidence=0.95,
        )
    )

    reading = await camera.read()
    assert reading.value.dominant_fabric_hint == "cotton"

    with pytest.raises(ValueError):
        VirtualHumiditySensor(percent=101.0)

    with pytest.raises(ValueError):
        await VirtualDrumMotor().set_target(2000.0)

    with pytest.raises(ValueError):
        await VirtualSteamValve().set_target(-1.0)
