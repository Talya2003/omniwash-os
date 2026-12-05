"""Master asynchronous state machine for the OmniWash laundry pipeline."""

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from omniwash.hal import (
    VirtualDrumMotor,
    VirtualFolderArm,
    VirtualSteamValve,
)
from omniwash.stages import (
    FinishingPlanner,
    FoldType,
    GarmentInput,
    GarmentSorter,
    PreWashPlanner,
)


class MachineState(str, Enum):
    IDLE = "IDLE"
    SORTING = "SORTING"
    PRE_TREATMENT = "PRE_TREATMENT"
    WASHING = "WASHING"
    DRYING = "DRYING"
    IRONING_FOLDING = "IRONING_FOLDING"
    COMPLETED = "COMPLETED"
    FAULT = "FAULT"
    EMERGENCY_STOP = "EMERGENCY_STOP"


@dataclass(frozen=True, slots=True)
class CycleResult:
    state: MachineState
    garment: GarmentInput
    sort_lane: str
    completed_states: tuple[MachineState, ...]
    emergency_stopped: bool = False


class MasterOrchestrator:
    """Coordinates the five-stage laundry cycle with immediate safe shutdown."""

    _TRANSITIONS: ClassVar[dict[MachineState, MachineState]] = {
        MachineState.IDLE: MachineState.SORTING,
        MachineState.SORTING: MachineState.PRE_TREATMENT,
        MachineState.PRE_TREATMENT: MachineState.WASHING,
        MachineState.WASHING: MachineState.DRYING,
        MachineState.DRYING: MachineState.IRONING_FOLDING,
        MachineState.IRONING_FOLDING: MachineState.COMPLETED,
    }

    def __init__(
        self,
        drum: VirtualDrumMotor | None = None,
        steam: VirtualSteamValve | None = None,
        arm: VirtualFolderArm | None = None,
    ) -> None:
        self.state = MachineState.IDLE
        self.drum = drum or VirtualDrumMotor()
        self.steam = steam or VirtualSteamValve()
        self.arm = arm or VirtualFolderArm()

    async def emergency_stop(self) -> None:
        """Override all active transitions and drive every actuator safe."""

        self.state = MachineState.EMERGENCY_STOP
        await self.drum.stop()
        await self.steam.stop()
        await self.arm.stop()

    async def run(self, garment: GarmentInput, emergency: bool = False) -> CycleResult:
        completed: list[MachineState] = []

        try:
            if emergency:
                await self.emergency_stop()
                return CycleResult(
                    self.state,
                    garment,
                    "blocked-by-emergency-stop",
                    tuple(completed),
                    True,
                )

            self.state = MachineState.SORTING
            sort_result = GarmentSorter().sort(garment)
            completed.append(self.state)

            self.state = MachineState.PRE_TREATMENT
            PreWashPlanner().plan(garment)
            completed.append(self.state)

            self.state = MachineState.WASHING
            rpm = 650.0 if garment.delicate_probability >= 0.65 else 1000.0
            await self.drum.set_target(rpm)
            await self.drum.stop()
            completed.append(self.state)

            self.state = MachineState.DRYING
            completed.append(self.state)

            self.state = MachineState.IRONING_FOLDING
            finishing = FinishingPlanner()
            ironing = finishing.plan_ironing(garment.fabric)
            await self.steam.set_target(ironing.roller_pressure_percent)

            fold_type = (
                FoldType.DELICATE if garment.delicate_probability >= 0.65 else FoldType.PANTS
            )
            folding = finishing.plan_folding(fold_type)
            for pose in folding.poses:
                await self.arm.move_to(pose)
            await self.arm.stop()
            await self.steam.stop()
            completed.append(self.state)

            self.state = MachineState.COMPLETED
            return CycleResult(
                self.state,
                garment,
                sort_result.lane.value,
                tuple(completed),
            )
        except (ValueError, RuntimeError):
            await self.emergency_stop()
            return CycleResult(
                MachineState.EMERGENCY_STOP,
                garment,
                "fault-blocked-route",
                tuple(completed),
                True,
            )

    @classmethod
    def validate_transition(cls, source: MachineState, target: MachineState) -> bool:
        """Validate that a normal forward transition is in the state graph."""

        return cls._TRANSITIONS.get(source) is target
