"""Unit tests for steam ironing and folding kinematics."""

import pytest

from omniwash.stages.finishing import FinishingPlanner, FoldType
from omniwash.stages.models import FabricType


def test_fabric_ironing_profiles_are_safe_and_distinct() -> None:
    planner = FinishingPlanner()

    silk = planner.plan_ironing(FabricType.SILK)
    linen = planner.plan_ironing(FabricType.LINEN)

    assert silk.steam_temperature_c == 110.0
    assert silk.roller_tension_n == 25.0
    assert linen.steam_temperature_c == 210.0
    assert linen.roller_pressure_percent == 75.0


@pytest.mark.parametrize("fold_type", list(FoldType))
def test_fold_paths_have_safe_bounded_poses(fold_type: FoldType) -> None:
    plan = FinishingPlanner().plan_folding(fold_type)

    assert plan.fold_type is fold_type
    assert len(plan.poses) == 4
    assert all(0.0 <= pose.x_mm <= 1000.0 for pose in plan.poses)
    assert all(0.0 <= pose.y_mm <= 1000.0 for pose in plan.poses)
    assert all(0.0 <= pose.z_mm <= 1000.0 for pose in plan.poses)


def test_delicate_fold_requires_closed_gripper_during_grasps() -> None:
    plan = FinishingPlanner().plan_folding(FoldType.DELICATE)

    assert plan.poses[1].gripper_closed is True
    assert plan.poses[2].gripper_closed is True
