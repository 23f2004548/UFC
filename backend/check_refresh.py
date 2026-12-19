"""Replay the most recent real card from an older in-memory snapshot."""
import csv
import gzip
import tempfile
from pathlib import Path
import history
from update_archive import validate


def replay():
    current = history.archive()
    newest = next(iter(current["events"].values()))
    root = history.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        events = "ufc_event_details.csv.gz"
        for file in root.glob("*.csv.gz"):
            if file.name != events:
                (stage / file.name).symlink_to(file.resolve())
        with gzip.open(root / events, "rt", encoding="utf-8-sig") as src, gzip.open(
            stage / events, "wt", encoding="utf-8", newline=""
        ) as dest:
            reader = csv.DictReader(src)
            out = csv.DictWriter(dest, fieldnames=reader.fieldnames)
            out.writeheader()
            out.writerows(row for row in reader if row["EVENT"].strip() != newest["name"])
        try:
            history.ROOT = stage
            prior = history.archive.__wrapped__()
        finally:
            history.ROOT = root
    validate(prior, current)
    assert newest["id"] not in prior["events"]
    assert len(current["bouts"]) - len(prior["bouts"]) == len(newest["fights"])
    for bout in newest["fights"]:
        for side, uid in enumerate(bout["ids"]):
            outcome = bout["outcomes"][side]
            baseline = prior["fighters"].get(uid, {}).get(outcome, 0)
            assert current["fighters"][uid][outcome] > baseline
    print(newest["name"], prior["coverage"]["bouts"], "to", len(current["bouts"]))


if __name__ == "__main__":
    replay()
