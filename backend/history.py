"""Independent, read-only UFC results archive. No demo DB or account required."""

import csv
import gzip
import re
import unicodedata
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from flask import Blueprint, abort, jsonify, request

history = Blueprint("history", __name__, url_prefix="/api/history")
ROOT = Path(__file__).parent / "archive"
ALIASES = {
    "Kai Kamaka": "Kai Kamaka III",
    "Patricio Freire": "Patricio Pitbull",
    "Rafael Cerquiera": "Rafael Cerqueira",
    "Bibulatov Magomed": "Magomed Bibulatov",
}
OUTCOMES = {
    "W/L": ("W", "L"),
    "L/W": ("L", "W"),
    "NC/NC": ("NC", "NC"),
    "D/D": ("D", "D"),
}


def key(name):
    plain = (
        unicodedata.normalize("NFKD", name.casefold())
        .encode("ascii", "ignore")
        .decode()
    )
    return re.sub("[^a-z0-9]+", "-", plain).strip("-")


def rows(table):
    with gzip.open(
        ROOT / f"ufc_{table}.csv.gz", "rt", encoding="utf-8-sig", newline=""
    ) as file:
        for raw in csv.DictReader(file):
            yield {k: value.strip() for k, value in raw.items()}


def identity(name, division):
    name = ALIASES.get(name, name)
    if name == "Bruno Silva":
        name += " (Middleweight)" if "Middleweight" in division else " (Flyweight)"
    return name


@lru_cache(maxsize=1)
def archive():
    events = {}
    for row in rows("event_details"):
        day = datetime.strptime(row["DATE"], "%B %d, %Y").date().isoformat()
        events[row["EVENT"]] = dict(
            id=row["URL"].split("/")[-1],
            name=row["EVENT"],
            day=day,
            location=row["LOCATION"],
            fights=[],
        )
    people = {}
    seen = set()
    for row in rows("fight_results"):
        event = events.get(row["EVENT"])
        uid = row["URL"].split("/")[-1]
        if event is None or uid in seen:
            continue
        seen.add(uid)
        division = row["WEIGHTCLASS"]
        names = [identity(n.strip(), division) for n in row["BOUT"].split(" vs. ")]
        ids = [key(n) for n in names]
        outcomes = OUTCOMES[row["OUTCOME"]]
        bout = dict(
            id=uid,
            day=event["day"],
            event=event["name"],
            eventId=event["id"],
            division=division,
            method=row["METHOD"],
            round=row["ROUND"],
            time=row["TIME"],
            names=names,
            ids=ids,
            outcomes=outcomes,
        )
        event["fights"].append(bout)
        for i, slug in enumerate(ids):
            fighter = people.setdefault(
                slug, dict(id=slug, name=names[i], W=0, L=0, D=0, NC=0, fights=[])
            )
            if not slug or fighter["name"] != names[i]:
                raise ValueError(
                    f"Identity collision: {slug} {names[i]} {fighter['name']}"
                )
            fighter[outcomes[i]] += 1
            fighter["fights"].append(dict(bout, side=i))
    for fighter in people.values():
        fighter["fights"].sort(key=lambda b: b["day"], reverse=True)
        fighter["day"] = fighter["fights"][0]["day"]
    cards = sorted(events.values(), key=lambda e: e["day"], reverse=True)
    fighters = sorted(people.values(), key=lambda f: (-len(f["fights"]), f["name"]))
    return {
        "fighters": {f["id"]: f for f in fighters},
        "events": {e["id"]: e for e in cards},
        "coverage": dict(
            first=cards[-1]["day"],
            last=cards[0]["day"],
            bouts=len(seen),
            fighters=len(fighters),
            events=len(cards),
        ),
    }


@history.get("/<kind>")
@history.get("/<kind>/<slug>")
def lookup(kind, slug=None):
    if kind not in ("fighters", "events"):
        abort(404)
    data = archive()
    entries = data[kind]
    meta = dict(
        coverage=data["coverage"], source="UFCStats via Greco1899/scrape_ufc_stats"
    )
    if slug:
        if slug not in entries:
            abort(404, "Archive entry not found")
        return jsonify(**meta, item=entries[slug])
    page = request.args.get("page", 1, type=int)
    if page < 1 or page > 10000:
        abort(400, "Invalid page")
    term = key(request.args.get("q", "")[:120])
    year = request.args.get("year")
    matches = []
    for entry in entries.values():
        searchable = entry["name"] + " " + entry.get("location", "")
        if term and term not in key(searchable):
            continue
        if year and not any(b["day"][:4] == year for b in entry["fights"]):
            continue
        summary = {k: v for k, v in entry.items() if k != "fights"}
        matches.append(dict(summary, count=len(entry["fights"])))
    return jsonify(
        **meta,
        items=matches[(page - 1) * 20 : page * 20],
        total=len(matches),
        page=page,
    )
