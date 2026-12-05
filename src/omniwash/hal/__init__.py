"""Hardware Abstraction Layer interfaces and implementations."""

from .models import (
    ActuatorStatus,
    ArmPose,
    DeviceHealth,
    OpticalReading,
    SensorReading,
)
from .protocols import (
    Actuator,
    HumiditySensor,
    OpticalCamera,
    Sensor,
    SteamValve,
    TurbiditySensor,
    WeightSensor,
)
from .virtual import (
    VirtualDrumMotor,
    VirtualFolderArm,
    VirtualHumiditySensor,
    VirtualOpticalCamera,
    VirtualSteamValve,
    VirtualTurbiditySensor,
    VirtualWeightSensor,
)

__all__ = [
    "Actuator",
    "ActuatorStatus",
    "ArmPose",
    "DeviceHealth",
    "HumiditySensor",
    "OpticalCamera",
    "OpticalReading",
    "Sensor",
    "SensorReading",
    "SteamValve",
    "TurbiditySensor",
    "VirtualDrumMotor",
    "VirtualFolderArm",
    "VirtualHumiditySensor",
    "VirtualOpticalCamera",
    "VirtualSteamValve",
    "VirtualTurbiditySensor",
    "VirtualWeightSensor",
    "WeightSensor",
]
