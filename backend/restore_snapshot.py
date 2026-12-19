"""Restore one private daily_snapshot.payload to a NEW staging database."""
import argparse
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parents[1] / "hosting" / "drizzle"
TABLES = {
    "favorites": ("cloud_favorite", 2),
    "picks": ("fan_pick", 3),
    "hidden": ("hidden_portrait", 1),
    "edits": ("published_edit", 3),
}


def restore(payload, destination):
    data = json.loads(payload)
    if not isinstance(data, dict) or data.keys() != TABLES.keys():
        raise ValueError("Expected a complete Roundbook snapshot")
    destination = Path(destination)
    os.close(os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    counts = {}
    try:
        with closing(sqlite3.connect(destination)) as db:
            for migration in sorted(MIGRATIONS.glob("*.sql")):
                db.executescript(migration.read_text(encoding="utf-8"))
            with db:
                for key, (table, width) in TABLES.items():
                    if not isinstance(data[key], list):
                        raise ValueError(f"Invalid {key} collection")
                    for item in data[key]:
                        row = [item] if width == 1 else item
                        if (not isinstance(row, list) or len(row) != width
                                or not all(isinstance(v, str) and v for v in row)):
                            raise ValueError(f"Invalid {key} row")
                        marks = ",".join(["?"] * width)
                        db.execute(f"INSERT INTO {table} VALUES ({marks})", row)
                    counts[key] = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                    if counts[key] != len(data[key]):
                        raise ValueError("Row count mismatch")
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Database integrity check failed")
    except BaseException:
        destination.unlink(missing_ok=True)
        raise
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(restore(args.payload.read_text(encoding="utf-8"), args.destination))
