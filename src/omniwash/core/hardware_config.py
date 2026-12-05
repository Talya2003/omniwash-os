"""Typed hardware profile configuration loader."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml


@dataclass(frozen=True, slots=True)
class SafetyLimits:
    max_temperature_c: float
    max_steam_pressure_bar: float
    door_pin_requires_closed: bool


@dataclass(frozen=True, slots=True)
class HardwareProfile:
    gpio: dict[str, int]
    i2c: dict[str, str]
    limits: SafetyLimits


@dataclass(frozen=True, slots=True)
class HardwareConfig:
    active_profile: Literal["simulation", "hardware"]
    profile: HardwareProfile


def load_hardware_config(path: str | Path) -> HardwareConfig:
    """Load and validate simulation or real-hardware settings."""

    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("Hardware configuration root must be a mapping")

    active_profile = data.get("active_profile")
    if active_profile not in ("simulation", "hardware"):
        raise ValueError("active_profile must be simulation or hardware")

    raw = data.get(active_profile)
    if not isinstance(raw, dict):
        raise TypeError(f"Missing {active_profile} hardware profile")

    gpio = raw.get("gpio")
    i2c = raw.get("i2c")
    limits = raw.get("limits")
    if not isinstance(gpio, dict) or not isinstance(i2c, dict) or not isinstance(limits, dict):
        raise TypeError("GPIO, I2C, and limits mappings are required")

    max_temperature = float(limits["max_temperature_c"])
    max_pressure = float(limits["max_steam_pressure_bar"])
    door_closed = bool(limits["door_pin_requires_closed"])
    if max_temperature <= 0.0 or max_pressure <= 0.0:
        raise ValueError("Hardware safety limits must be positive")

    return HardwareConfig(
        active_profile,
        HardwareProfile(
            gpio={str(key): int(value) for key, value in gpio.items()},
            i2c={str(key): str(value) for key, value in i2c.items()},
            limits=SafetyLimits(max_temperature, max_pressure, door_closed),
        ),
    )
