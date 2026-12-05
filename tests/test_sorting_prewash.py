"""Unit tests for garment sorting and stain pre-treatment."""

import pytest

from omniwash.stages import (
    ColorFamily,
    FabricType,
    GarmentInput,
    GarmentSorter,
    PreWashPlanner,
    SortLane,
    StainType,
)


def test_sorter_routes_delicate_silk_to_delicates() -> None:
    garment = GarmentInput(
        rfid_tag="RFID-001",
        weight_kg=1.2,
        fabric=FabricType.SILK,
        color=ColorFamily.LIGHT,
        delicate_probability=0.92,
        optical_confidence=0.98,
    )

    result = GarmentSorter().sort(garment)

    assert result.lane is SortLane.DELICATES
    assert result.delicate is True
    assert result.rfid_tag == "RFID-001"


def test_sorter_routes_low_confidence_to_review() -> None:
    garment = GarmentInput(
        rfid_tag=None,
        weight_kg=2.0,
        fabric=FabricType.UNKNOWN,
        color=ColorFamily.UNKNOWN,
        delicate_probability=0.5,
        optical_confidence=0.4,
    )

    result = GarmentSorter().sort(garment)

    assert result.lane is SortLane.REVIEW


def test_prewash_plans_oil_stain_with_reduced_delicate_pressure() -> None:
    garment = GarmentInput(
        rfid_tag="RFID-002",
        weight_kg=2.0,
        fabric=FabricType.SILK,
        color=ColorFamily.DARK,
        delicate_probability=0.8,
        optical_confidence=0.95,
        stain=StainType.OIL,
        stain_x_mm=620.0,
        stain_y_mm=410.0,
    )

    plan = PreWashPlanner().plan(garment)

    assert plan.stain is StainType.OIL
    assert plan.stain_agent_ml > 0.0
    assert len(plan.jet_targets) == 3
    assert all(target.pressure_bar == 1.2 for target in plan.jet_targets)


def test_prewash_rejects_invalid_coordinates() -> None:
    garment = GarmentInput(
        rfid_tag=None,
        weight_kg=1.0,
        fabric=FabricType.COTTON,
        color=ColorFamily.WHITE,
        delicate_probability=0.1,
        optical_confidence=0.9,
        stain=StainType.WINE,
        stain_x_mm=1200.0,
        stain_y_mm=500.0,
    )

    with pytest.raises(ValueError, match="coordinates"):
        PreWashPlanner().plan(garment)
