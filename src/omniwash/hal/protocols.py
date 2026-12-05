"""Protocol interfaces for sensors and actuators."""

from typing import Protocol, runtime_checkable

from .models import ActuatorStatus, ArmPose, OpticalReading, SensorReading


@runtime_checkable
class Sensor[T](Protocol):
    """Read-only asynchronous sensor contract."""

    @property
    def device_id(self) -> str: ...

    async def read(self) -> SensorReading[T]: ...


@runtime_checkable
class Actuator(Protocol):
    """Common asynchronous actuator contract."""

    @property
    def device_id(self) -> str: ...

    async def set_target(self, target: float) -> None: ...

    async def read_status(self) -> ActuatorStatus: ...

    async def stop(self) -> None: ...


class WeightSensor(Sensor[float], Protocol):
    """Garment load sensor in kilograms."""


class TurbiditySensor(Sensor[float], Protocol):
    """Wash-water turbidity sensor in NTU."""


class HumiditySensor(Sensor[float], Protocol):
    """Dryer ambient humidity sensor in percent relative humidity."""


class OpticalCamera(Sensor[OpticalReading], Protocol):
    """In-bay optical garment inspection camera."""


class DrumMotor(Actuator, Protocol):
    """Drum motor controller in revolutions per minute."""


class SteamValve(Actuator, Protocol):
    """Steam valve controller in percent open."""


class FolderArm(Actuator, Protocol):
    """Three-axis folding arm with wrist and gripper state."""

    async def move_to(self, pose: ArmPose) -> None: ...

    async def read_pose(self) -> ArmPose: ...
