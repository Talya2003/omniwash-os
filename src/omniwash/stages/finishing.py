"""Steam ironing and robotic folding kinematics for finished garments."""

from dataclasses import dataclass
from enum import Enum

from omniwash.hal import ArmPose

from .models import FabricType


class FoldType(str, Enum):
    SHIRT = "shirt"
    PANTS = "pants"
    TOWEL = "towel"
    DELICATE = "delicate"


@dataclass(frozen=True, slots=True)
class IroningPlan:
    fabric: FabricType
    steam_temperature_c: float
    roller_tension_n: float
    roller_pressure_percent: float


@dataclass(frozen=True, slots=True)
class FoldingPlan:
    fold_type: FoldType
    poses: tuple[ArmPose, ...]


class FinishingPlanner:
    """Compute bounded steam, roller, arm-pose, and fold plans."""

    def plan_ironing(self, fabric: FabricType) -> IroningPlan:
        profiles: dict[FabricType, tuple[float, float, float]] = {
            FabricType.COTTON: (180.0, 70.0, 65.0),
            FabricType.LINEN: (210.0, 80.0, 75.0),
            FabricType.SYNTHETIC: (130.0, 45.0, 35.0),
            FabricType.SILK: (110.0, 25.0, 20.0),
            FabricType.WOOL: (140.0, 35.0, 30.0),
            FabricType.MIXED: (150.0, 55.0, 50.0),
            FabricType.UNKNOWN: (140.0, 40.0, 35.0),
        }
        temperature, tension, pressure = profiles[fabric]
        return IroningPlan(fabric, temperature, tension, pressure)

    def plan_folding(self, fold_type: FoldType) -> FoldingPlan:
        paths: dict[FoldType, tuple[tuple[float, float, float, float, bool], ...]] = {
            FoldType.SHIRT: (
                (500.0, 500.0, 180.0, 0.0, False),
                (300.0, 500.0, 220.0, -45.0, True),
                (700.0, 500.0, 220.0, 45.0, True),
                (500.0, 500.0, 120.0, 0.0, False),
            ),
            FoldType.PANTS: (
                (500.0, 600.0, 180.0, 0.0, False),
                (500.0, 350.0, 220.0, 90.0, True),
                (500.0, 650.0, 220.0, -90.0, True),
                (500.0, 500.0, 100.0, 0.0, False),
            ),
            FoldType.TOWEL: (
                (500.0, 500.0, 200.0, 0.0, False),
                (350.0, 500.0, 180.0, 0.0, True),
                (650.0, 500.0, 180.0, 0.0, True),
                (500.0, 500.0, 100.0, 0.0, False),
            ),
            FoldType.DELICATE: (
                (500.0, 500.0, 160.0, 0.0, False),
                (420.0, 500.0, 200.0, -30.0, True),
                (580.0, 500.0, 200.0, 30.0, True),
                (500.0, 500.0, 100.0, 0.0, False),
            ),
        }

        poses = tuple(
            ArmPose(x_mm=x, y_mm=y, z_mm=z, wrist_deg=wrist, gripper_closed=gripper)
            for x, y, z, wrist, gripper in paths[fold_type]
        )
        for pose in poses:
            if not (0.0 <= pose.x_mm <= 1000.0 and 0.0 <= pose.y_mm <= 1000.0):
                raise ValueError("Fold pose is outside the Cartesian work area")
            if not 0.0 <= pose.z_mm <= 1000.0:
                raise ValueError("Fold pose Z coordinate is out of bounds")
        return FoldingPlan(fold_type, poses)
