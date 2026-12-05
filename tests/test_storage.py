"""SQLite crash-recovery persistence tests."""

from pathlib import Path

from omniwash.core import CycleStorage


def test_cycle_history_and_latest_recovery(tmp_path: Path) -> None:
    storage = CycleStorage(tmp_path / "cycles.sqlite3")
    cycle_id = storage.save_cycle(
        garment_rfid="RFID-RECOVER-01",
        state="WASHING",
        lane="darks",
        completed_states=("SORTING", "PRE_TREATMENT"),
        emergency_stopped=False,
    )

    latest = storage.latest_incomplete_cycle()

    assert latest is not None
    assert latest.id == cycle_id
    assert latest.garment_rfid == "RFID-RECOVER-01"
    assert latest.state == "WASHING"
    assert latest.completed_states == ("SORTING", "PRE_TREATMENT")


def test_completed_cycle_is_not_reported_for_resume(tmp_path: Path) -> None:
    storage = CycleStorage(tmp_path / "cycles.sqlite3")
    storage.save_cycle(
        garment_rfid="RFID-DONE-01",
        state="COMPLETED",
        lane="delicates",
        completed_states=("SORTING", "PRE_TREATMENT", "WASHING", "DRYING", "IRONING_FOLDING"),
        emergency_stopped=False,
    )

    assert storage.latest_incomplete_cycle() is None
    assert storage.latest_cycle() is not None
