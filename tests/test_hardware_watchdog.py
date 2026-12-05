"""Tests for typed hardware configuration and real-time safety watchdog."""

from pathlib import Path

import pytest

from omniwash.core import (
    HardwareConfig,
    SafetySnapshot,
    SafetyWatchdog,
    load_hardware_config,
)


def test_hardware_yaml_loads_simulation_profile() -> None:
    config = load_hardware_config(Path("config/hardware.yaml"))

    assert isinstance(config, HardwareConfig)
    assert config.active_profile == "simulation"
    assert config.profile.gpio["door_sensor"] == 18
    assert config.profile.i2c["temperature"] == "0x48"


@pytest.mark.asyncio
async def test_watchdog_triggers_over_temperature_emergency() -> None:
    config = load_hardware_config(Path("config/hardware.yaml"))
    stopped = False

    async def emergency() -> None:
        nonlocal stopped
        stopped = True

    watchdog = SafetyWatchdog(config.profile, emergency)
    fault = await watchdog.evaluate_and_stop(
        SafetySnapshot(temperature_c=225.0, steam_pressure_bar=1.0, door_closed=True)
    )

    assert fault is not None
    assert "Over-temperature" in fault.reason
    assert stopped is True


@pytest.mark.asyncio
async def test_watchdog_rejects_open_door() -> None:
    config = load_hardware_config(Path("config/hardware.yaml"))

    async def emergency() -> None:
        return None

    watchdog = SafetyWatchdog(config.profile, emergency)
    fault = await watchdog.check(
        SafetySnapshot(temperature_c=100.0, steam_pressure_bar=1.0, door_closed=False)
    )

    assert fault is not None
    assert "door" in fault.reason.lower()
