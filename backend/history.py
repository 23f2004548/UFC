import json
"""Independent, read-only UFC results archive. No demo DB or account required."""

import csv
from stats import enrich, division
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
    if table == "fight_stats":
        for i in range(1, 5):
            yield from rows(f"fight_stats_{i}")
        return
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
            pair=row["BOUT"],
            referee=row["REFEREE"],
            details=row["DETAILS"],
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
    bouts, rounds = enrich(people, events, rows, key, identity)
    return {
        "bouts": bouts,
        "rounds": rounds,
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
        searchable = (
            entry["name"]
            + " "
            + entry.get("location", "")
            + " "
            + entry.get("bio", {}).get("nickname", "")
        )
        if kind == "events":
            searchable += " " + " ".join(" ".join(b["names"]) for b in entry["fights"])
        if term and term not in key(searchable):
            continue
        weight = request.args.get("division")
        if (year or weight) and not any(
            (not year or b["day"][:4] == year)
            and (not weight or division(b["division"]) == weight)
            for b in entry["fights"]
        ):
            continue
        summary = {k: v for k, v in entry.items() if k != "fights"}
        if kind == "events" and entry["fights"]:
            summary["pairing"] = entry["fights"][0]["ids"]
        matches.append(dict(summary, count=len(entry["fights"])))
    return jsonify(
        **meta,
        items=matches[(page - 1) * 20 : page * 20],
        total=len(matches),
        page=page,
    )


@history.get("/fight/<uid>")
def fight(uid):
    data = archive()
    if uid not in data["bouts"]:
        abort(404)
    return jsonify(bout=data["bouts"][uid], rounds=data["rounds"].get(uid, []))


@history.get("/overview")
def overview():
    data = archive()
    cards = list(data["events"].values())
    return jsonify(
        coverage=data["coverage"],
        measured=len(data["rounds"]),
        revision=json.loads((ROOT / "revision.json").read_text()),
        events=cards[:6],
        roster=[
            dict(
                id=f["id"],
                name=f["name"],
                count=len(f["fights"]),
                W=f["W"],
                L=f["L"],
                D=f["D"],
                NC=f["NC"],
            )
            for f in data["fighters"].values()
        ],
    )


@history.get("/leaders")
@lru_cache(maxsize=1)
def leaders():
    data = archive()
    tables = {}
    for b in data["bouts"].values():
        for d in {"All divisions", division(b["division"])}:
            table = tables.setdefault(d, {})
            for i, f in enumerate(b["ids"]):
                row = table.setdefault(
                    f,
                    dict(
                        id=f,
                        name=b["names"][i],
                        bouts=0,
                        wins=0,
                        ko=0,
                        sub=0,
                        measured=0,
                        sig=0,
                        td=0,
                        kd=0,
                    ),
                )
                row["bouts"] += 1
                if b["outcomes"][i] == "W":
                    row["wins"] += 1
                    row["ko"] += int("KO" in b["method"])
                    row["sub"] += int(b["method"] == "Submission")
                if "totals" in b:
                    row["measured"] += 1
                    for k in ("sig", "td", "kd"):
                        row[k] += b["totals"][i][k]
    return {d: list(t.values()) for d, t in tables.items() if len(t) >= 10}

@history.get("/atlas")
@lru_cache(maxsize=1)
def atlas():
    events = []
    titles = []
    previous = {}
    for event in reversed(list(archive()["events"].values())):
        participants = []
        for b in reversed(event["fights"]):
            participants.extend(b["ids"])
            belt = b["division"]
            if not (belt.startswith("UFC ") and belt.endswith(" Title Bout")) or "Tournament" in belt:
                continue
            belt = belt[4:-11]
            winner = b["ids"][b["outcomes"].index("W")] if "W" in b["outcomes"] else None
            repeat = bool(winner and previous.get(belt) == winner)
            if winner:
                previous[belt] = winner
            titles.append(dict(id=b["id"], day=b["day"], belt=belt, winner=winner,
                               repeat=repeat, names=b["names"], ids=b["ids"], result=b["outcomes"][0]))
        events.append(dict(id=event["id"], name=event["name"], day=event["day"],
                           location=event["location"], fighters=participants))
    return dict(events=events[::-1], titles=titles[::-1])
