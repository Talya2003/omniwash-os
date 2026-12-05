"""Typed HAL values shared by real devices and simulators."""

from dataclasses import dataclass
from enum import Enum


class DeviceHealth(str, Enum):
    """Lifecycle health reported by a HAL device."""

    OK = "ok"
    DEGRADED = "degraded"
    FAULT = "fault"
    OFFLINE = "offline"


@dataclass(frozen=True, slots=True)
class SensorReading[T]:
    """A timestamped, quality-qualified sensor value."""

    device_id: str
    value: T
    timestamp_ns: int
    quality: float = 1.0


@dataclass(frozen=True, slots=True)
class OpticalReading:
    """Result from the in-bay optical garment camera."""

    average_rgb: tuple[int, int, int]
    dominant_fabric_hint: str
    delicate_probability: float
    confidence: float


@dataclass(frozen=True, slots=True)
class ArmPose:
    """Cartesian folding-arm pose in millimetres and degrees."""

    x_mm: float
    y_mm: float
    z_mm: float
    wrist_deg: float
    gripper_closed: bool = False


@dataclass(frozen=True, slots=True)
class ActuatorStatus:
    """Common state returned by virtual and physical actuators."""

    target: float
    current: float
    health: DeviceHealth
