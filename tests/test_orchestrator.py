"""End-to-end integration tests for the master orchestrator."""

import pytest

from omniwash.core import MachineState, MasterOrchestrator
from omniwash.hal import VirtualDrumMotor, VirtualFolderArm, VirtualSteamValve
from omniwash.stages import ColorFamily, FabricType, GarmentInput, StainType


def silk_garment() -> GarmentInput:
    return GarmentInput(
        rfid_tag="RFID-SILK-01",
        weight_kg=1.2,
        fabric=FabricType.SILK,
        color=ColorFamily.LIGHT,
        delicate_probability=0.82,
        optical_confidence=0.97,
        stain=StainType.OIL,
        stain_x_mm=620.0,
        stain_y_mm=410.0,
    )


def denim_garment() -> GarmentInput:
    return GarmentInput(
        rfid_tag="RFID-JEANS-01",
        weight_kg=5.8,
        fabric=FabricType.COTTON,
        color=ColorFamily.DARK,
        delicate_probability=0.05,
        optical_confidence=0.96,
        stain=StainType.GRASS,
        stain_x_mm=510.0,
        stain_y_mm=480.0,
    )


@pytest.mark.asyncio
async def test_full_silk_cycle_completes() -> None:
    result = await MasterOrchestrator().run(silk_garment())

    assert result.state is MachineState.COMPLETED
    assert result.sort_lane == "delicates"
    assert len(result.completed_states) == 5
    assert result.emergency_stopped is False


@pytest.mark.asyncio
async def test_full_denim_cycle_completes() -> None:
    result = await MasterOrchestrator().run(denim_garment())

    assert result.state is MachineState.COMPLETED
    assert result.sort_lane == "darks"
    assert result.emergency_stopped is False


@pytest.mark.asyncio
async def test_emergency_stop_immediately_stops_all_actuators() -> None:
    drum = VirtualDrumMotor()
    steam = VirtualSteamValve()
    arm = VirtualFolderArm()
    await drum.set_target(900.0)
    await steam.set_target(50.0)

    orchestrator = MasterOrchestrator(drum, steam, arm)
    result = await orchestrator.run(silk_garment(), emergency=True)

    assert result.state is MachineState.EMERGENCY_STOP
    assert result.emergency_stopped is True
    assert (await drum.read_status()).current == 0.0
    assert (await steam.read_status()).current == 0.0
    assert (await arm.read_status()).health.value == "ok"


def test_state_transition_graph_is_sequential() -> None:
    assert MasterOrchestrator.validate_transition(MachineState.IDLE, MachineState.SORTING)
    assert MasterOrchestrator.validate_transition(MachineState.WASHING, MachineState.DRYING)
    assert not MasterOrchestrator.validate_transition(MachineState.IDLE, MachineState.COMPLETED)
