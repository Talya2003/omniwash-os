"""Real-time safety watchdog for hardware faults."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from .hardware_config import HardwareProfile


@dataclass(frozen=True, slots=True)
class SafetySnapshot:
    temperature_c: float
    steam_pressure_bar: float
    door_closed: bool


@dataclass(frozen=True, slots=True)
class WatchdogFault:
    reason: str


class SafetyWatchdog:
    """Monitor machine safety evidence and trigger an async emergency callback."""

    def __init__(
        self,
        profile: HardwareProfile,
        emergency_callback: Callable[[], Awaitable[None]],
        poll_interval_seconds: float = 0.1,
    ) -> None:
        self.profile = profile
        self.emergency_callback = emergency_callback
        self.poll_interval_seconds = poll_interval_seconds
        self.running = False
        self._task: asyncio.Task[None] | None = None

    async def check(self, snapshot: SafetySnapshot) -> WatchdogFault | None:
        limits = self.profile.limits
        if snapshot.temperature_c > limits.max_temperature_c:
            return WatchdogFault("Over-temperature detected")
        if snapshot.steam_pressure_bar > limits.max_steam_pressure_bar:
            return WatchdogFault("Steam pressure exceeded safety limit")
        if limits.door_pin_requires_closed and not snapshot.door_closed:
            return WatchdogFault("Machine door opened during operation")
        return None

    async def evaluate_and_stop(self, snapshot: SafetySnapshot) -> WatchdogFault | None:
        fault = await self.check(snapshot)
        if fault is not None:
            await self.emergency_callback()
        return fault

    async def run(
        self,
        snapshot_provider: Callable[[], Awaitable[SafetySnapshot]],
    ) -> None:
        self.running = True
        try:
            while self.running:
                snapshot = await snapshot_provider()
                if await self.evaluate_and_stop(snapshot) is not None:
                    break
                await asyncio.sleep(self.poll_interval_seconds)
        finally:
            self.running = False

    def start(
        self, snapshot_provider: Callable[[], Awaitable[SafetySnapshot]]
    ) -> asyncio.Task[None]:
        self._task = asyncio.create_task(self.run(snapshot_provider))
        return self._task

    async def stop(self) -> None:
        self.running = False
        if self._task is not None:
            await self._task
            self._task = None
