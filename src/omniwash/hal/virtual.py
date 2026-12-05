"""Deterministic virtual devices for OmniWash simulation and tests."""

from time import monotonic_ns

from .models import ActuatorStatus, ArmPose, DeviceHealth, OpticalReading, SensorReading


class VirtualWeightSensor:
    """Virtual garment-load scale in kilograms."""

    def __init__(self, device_id: str = "weight-01", kilograms: float = 0.0) -> None:
        self.device_id = device_id
        self._kilograms = 0.0
        self.set_weight(kilograms)

    def set_weight(self, kilograms: float) -> None:
        if kilograms < 0.0:
            raise ValueError("Weight cannot be negative")
        self._kilograms = min(kilograms, 50.0)

    async def read(self) -> SensorReading[float]:
        return SensorReading(self.device_id, self._kilograms, monotonic_ns(), 1.0)


class VirtualTurbiditySensor:
    """Virtual wash-water turbidity sensor in NTU."""

    def __init__(self, device_id: str = "turbidity-01", ntu: float = 0.0) -> None:
        self.device_id = device_id
        self._ntu = 0.0
        self.set_ntu(ntu)

    def set_ntu(self, ntu: float) -> None:
        if ntu < 0.0:
            raise ValueError("Turbidity cannot be negative")
        self._ntu = min(ntu, 5000.0)

    async def read(self) -> SensorReading[float]:
        return SensorReading(self.device_id, self._ntu, monotonic_ns(), 1.0)


class VirtualHumiditySensor:
    """Virtual dryer humidity sensor in percent relative humidity."""

    def __init__(self, device_id: str = "humidity-01", percent: float = 50.0) -> None:
        self.device_id = device_id
        self._percent = 50.0
        self.set_humidity(percent)

    def set_humidity(self, percent: float) -> None:
        if not 0.0 <= percent <= 100.0:
            raise ValueError("Humidity must be between 0 and 100 percent")
        self._percent = percent

    async def read(self) -> SensorReading[float]:
        return SensorReading(self.device_id, self._percent, monotonic_ns(), 1.0)


class VirtualOpticalCamera:
    """Virtual optical camera with controllable garment-analysis output."""

    def __init__(self, device_id: str = "camera-01") -> None:
        self.device_id = device_id
        self._reading = OpticalReading(
            average_rgb=(128, 128, 128),
            dominant_fabric_hint="unknown",
            delicate_probability=0.0,
            confidence=0.0,
        )

    def set_reading(self, reading: OpticalReading) -> None:
        if not 0.0 <= reading.delicate_probability <= 1.0:
            raise ValueError("Delicate probability must be between 0 and 1")
        if not 0.0 <= reading.confidence <= 1.0:
            raise ValueError("Confidence must be between 0 and 1")
        self._reading = reading

    async def read(self) -> SensorReading[OpticalReading]:
        return SensorReading(
            self.device_id, self._reading, monotonic_ns(), self._reading.confidence
        )


class VirtualDrumMotor:
    """Virtual drum motor with a bounded RPM target."""

    def __init__(self, device_id: str = "drum-motor-01") -> None:
        self.device_id = device_id
        self._target = 0.0
        self._current = 0.0
        self.health = DeviceHealth.OK

    async def set_target(self, target: float) -> None:
        if not 0.0 <= target <= 1800.0:
            raise ValueError("Drum RPM must be between 0 and 1800")
        self._target = target
        self._current = target

    async def read_status(self) -> ActuatorStatus:
        return ActuatorStatus(self._target, self._current, self.health)

    async def stop(self) -> None:
        self._target = 0.0
        self._current = 0.0


class VirtualSteamValve:
    """Virtual proportional steam valve."""

    def __init__(self, device_id: str = "steam-valve-01") -> None:
        self.device_id = device_id
        self._target = 0.0
        self._current = 0.0
        self.health = DeviceHealth.OK

    async def set_target(self, target: float) -> None:
        if not 0.0 <= target <= 100.0:
            raise ValueError("Valve opening must be between 0 and 100 percent")
        self._target = target
        self._current = target

    async def read_status(self) -> ActuatorStatus:
        return ActuatorStatus(self._target, self._current, self.health)

    async def stop(self) -> None:
        self._target = 0.0
        self._current = 0.0


class VirtualFolderArm:
    """Virtual three-axis folding arm with gripper and wrist state."""

    _HOME = ArmPose(x_mm=500.0, y_mm=500.0, z_mm=100.0, wrist_deg=0.0)

    def __init__(self, device_id: str = "folder-arm-01") -> None:
        self.device_id = device_id
        self._pose = self._HOME
        self.health = DeviceHealth.OK

    async def move_to(self, pose: ArmPose) -> None:
        if not 0.0 <= pose.x_mm <= 1000.0:
            raise ValueError("Arm X position must be between 0 and 1000 mm")
        if not 0.0 <= pose.y_mm <= 1000.0:
            raise ValueError("Arm Y position must be between 0 and 1000 mm")
        if not 0.0 <= pose.z_mm <= 1000.0:
            raise ValueError("Arm Z position must be between 0 and 1000 mm")
        if not -180.0 <= pose.wrist_deg <= 180.0:
            raise ValueError("Wrist angle must be between -180 and 180 degrees")
        self._pose = pose

    async def read_pose(self) -> ArmPose:
        return self._pose

    async def set_target(self, target: float) -> None:
        del target

    async def read_status(self) -> ActuatorStatus:
        return ActuatorStatus(1.0, 1.0, self.health)

    async def stop(self) -> None:
        self._pose = self._HOME
        self.health = DeviceHealth.OK
