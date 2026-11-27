"""Prospective event ledger. Empty until operators enter actual field records."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from .sources import sha256


SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS plots (
    farm_id TEXT NOT NULL, plot_id TEXT NOT NULL, block_id TEXT NOT NULL,
    crop TEXT NOT NULL, arm TEXT NOT NULL CHECK(arm IN ('hmaos','standard_practice')),
    cropped_area_m2 REAL CHECK(cropped_area_m2 IS NULL OR cropped_area_m2 > 0),
    PRIMARY KEY(farm_id, plot_id)
);
CREATE TABLE IF NOT EXISTS events (
    event_id INTEGER PRIMARY KEY,
    farm_id TEXT NOT NULL, plot_id TEXT NOT NULL,
    observed_at_utc TEXT NOT NULL, entered_at_utc TEXT NOT NULL,
    event_type TEXT NOT NULL CHECK(event_type IN ('soil','weather','irrigation','amendment','decision','harvest','harvest_closeout','override','sensor_qc')),
    variable TEXT NOT NULL, value REAL, unit TEXT, source TEXT NOT NULL,
    actor TEXT NOT NULL, note TEXT,
    FOREIGN KEY(farm_id, plot_id) REFERENCES plots(farm_id, plot_id)
);
CREATE INDEX IF NOT EXISTS events_plot_time ON events(farm_id, plot_id, observed_at_utc);
CREATE TRIGGER IF NOT EXISTS plots_no_update BEFORE UPDATE ON plots
BEGIN SELECT RAISE(ABORT, 'assignments are immutable'); END;
CREATE TRIGGER IF NOT EXISTS plots_no_delete BEFORE DELETE ON plots
BEGIN SELECT RAISE(ABORT, 'assignments are immutable'); END;
CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events
BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
"""


def _utc(value: str) -> str:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("A timezone-aware ISO timestamp is required")
    return parsed.astimezone(timezone.utc).isoformat()


class PilotStore:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA)

    def close(self) -> None:
        self.connection.close()

    def import_assignments(self, assignments: Path) -> int:
        protocol_file = assignments.with_suffix(".protocol.json")
        if not protocol_file.exists() or json.loads(protocol_file.read_text()).get("assignment_sha256") != sha256(assignments):
            raise ValueError("Assignment file digest does not match its recorded protocol")
        with assignments.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        if any(row.get("assignment_status") != "planned_not_executed" for row in rows):
            raise ValueError("Input must be the untouched planned assignment file")
        with self.connection:
            for row in rows:
                self.connection.execute(
                    "INSERT INTO plots(farm_id,plot_id,block_id,crop,arm,cropped_area_m2) VALUES(?,?,?,?,?,?)",
                    (row["farm_id"], row["plot_id"], row["block_id"], row["crop"], row["arm"],
                     float(row["cropped_area_m2"])))
        return len(rows)

    def add_event(self, *, farm_id: str, plot_id: str, observed_at: str,
                  event_type: str, variable: str, value: float | None,
                  unit: str | None, source: str, actor: str, note: str | None = None) -> int:
        if not all([farm_id, plot_id, event_type, variable, source, actor]):
            raise ValueError("Farm, plot, event type, variable, source and actor are required")
        if event_type in {"soil", "weather", "irrigation", "amendment", "harvest"} and (value is None or not unit):
            raise ValueError("Measured physical events need a numeric value and unit")
        if event_type == "harvest" and variable == "fresh_mass" and (unit != "kg" or value < 0):
            raise ValueError("Primary fresh harvest must be a nonnegative kg measurement")
        with self.connection:
            cursor = self.connection.execute(
                """INSERT INTO events(farm_id,plot_id,observed_at_utc,entered_at_utc,
                   event_type,variable,value,unit,source,actor,note)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (farm_id, plot_id, _utc(observed_at), datetime.now(timezone.utc).isoformat(),
                 event_type, variable, value, unit, source, actor, note))
        return cursor.lastrowid
