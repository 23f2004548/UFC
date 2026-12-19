"""Compact published weekly ranks. Run with the dated CSV linked in README."""
import csv
import json
from pathlib import Path
import sys
from history import key

def build(file):
    with open(file, encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    dates = sorted({r["date"] for r in rows})
    series = {}
    for row in rows:
        slug = key(row["fighter"].replace("ł", "l"))
        if slug == "bruno-silva":
            slug += "-middleweight" if row["weightclass"] == "Middleweight" else "-flyweight"
        l = series.setdefault(slug, {}).setdefault(row["weightclass"], [])
        index = dates.index(row["date"])
        rank = int(row["rank"])
        if l and l[-1][1] == index - 1 and l[-1][2] == rank:
            l[-1][1] = index
        else:
            l.append([index, index, rank])
    return dict(dates=dates, series=series)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "frontend/app/weekly.json"
    path.write_text(json.dumps(build(sys.argv[1]), separators=(",", ":")) + "\n")
