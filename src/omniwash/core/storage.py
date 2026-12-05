"""SQLite cycle-history persistence and crash recovery."""

import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CycleRecord:
    id: int
    garment_rfid: str | None
    state: str
    lane: str
    completed_states: tuple[str, ...]
    emergency_stopped: bool


class CycleStorage:
    """Persist machine cycle state for power-loss recovery."""

    def __init__(self, database_path: str | Path = "data/omniwash.sqlite3") -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS cycles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    garment_rfid TEXT,
                    state TEXT NOT NULL,
                    lane TEXT NOT NULL,
                    completed_states TEXT NOT NULL,
                    emergency_stopped INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def save_cycle(
        self,
        *,
        garment_rfid: str | None,
        state: str,
        lane: str,
        completed_states: tuple[str, ...],
        emergency_stopped: bool,
    ) -> int:
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO cycles
                    (garment_rfid, state, lane, completed_states, emergency_stopped)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    garment_rfid,
                    state,
                    lane,
                    ",".join(completed_states),
                    int(emergency_stopped),
                ),
            )
            if cursor.lastrowid is None:
                raise RuntimeError("SQLite did not return a cycle ID")
            return cursor.lastrowid

    def latest_incomplete_cycle(self) -> CycleRecord | None:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT id, garment_rfid, state, lane, completed_states, emergency_stopped
                FROM cycles
                WHERE state NOT IN ('COMPLETED', 'EMERGENCY_STOP')
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()
        if row is None:
            return None
        completed = tuple(part for part in str(row[4]).split(",") if part)
        return CycleRecord(row[0], row[1], row[2], row[3], completed, bool(row[5]))

    def latest_cycle(self) -> CycleRecord | None:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT id, garment_rfid, state, lane, completed_states, emergency_stopped
                FROM cycles
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()
        if row is None:
            return None
        completed = tuple(part for part in str(row[4]).split(",") if part)
        return CycleRecord(row[0], row[1], row[2], row[3], completed, bool(row[5]))

    def history(self, limit: int = 20) -> list[CycleRecord]:
        """Return recent cycle records newest-first for dashboard rendering."""

        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(
                """
                SELECT id, garment_rfid, state, lane, completed_states, emergency_stopped
                FROM cycles
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            CycleRecord(
                row[0],
                row[1],
                row[2],
                row[3],
                tuple(part for part in str(row[4]).split(",") if part),
                bool(row[5]),
            )
            for row in rows
        ]
