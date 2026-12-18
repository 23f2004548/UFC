"""Upsert complete, immutable-ID demo rows. Never delete missing records."""

import asyncio
import os
from datetime import date

import httpx
from sqlalchemy import inspect
from models import db, Fighter, Ranking, Event, Fight, Round
from fixtures import season


async def fetch():
    url = os.getenv("DEMO_FEED_URL")
    if not url:
        return await asyncio.to_thread(season)
    if not url.startswith("https://"):
        raise ValueError("Feed requires HTTPS")
    headers = {}
    if os.getenv("DEMO_FEED_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["DEMO_FEED_KEY"]
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()


def sync(data):
    tables = dict(
        fighters=Fighter, events=Event, rankings=Ranking, fights=Fight, rounds=Round
    )
    if set(data) != set(tables):
        raise ValueError("Unexpected feed schema")
    fighters = {f["slug"]: f["division"] for f in data["fighters"]}
    bouts = {f["slug"]: f for f in data["fights"]}
    events = {e["slug"] for e in data["events"]}
    if not fighters or not events or not bouts:
        raise ValueError("Empty demo season")
    for rank in data["rankings"]:
        if fighters.get(rank["fighter"]) != rank["division"]:
            raise ValueError("Invalid ranking")
    for fight in bouts.values():
        if (
            fight["event"] not in events
            or fighters[fight["red"]] != fighters[fight["blue"]]
        ):
            raise ValueError("Mismatched fight")
    pairs = {}
    for row in data["rounds"]:
        if bouts[row["fight"]]["result"] == "scheduled":
            raise ValueError("Scheduled fight has stats")
        pairs.setdefault((row["fight"], row["number"]), {})[row["corner"]] = row[
            "seconds"
        ]
    if any(len(p) != 2 or len(set(p.values())) != 1 for p in pairs.values()):
        raise ValueError("Unpaired round")
    measured = {fight for fight, _ in pairs}
    if measured != {f["slug"] for f in bouts.values() if f["result"] != "scheduled"}:
        raise ValueError("Missing completed fight stats")
    for key in measured:
        numbers = sorted(n for fight, n in pairs if fight == key)
        if numbers != list(range(1, len(numbers) + 1)):
            raise ValueError("Round numbers must start at one and be consecutive")
    try:
        for key, model in tables.items():
            pk = [col.name for col in inspect(model).primary_key]
            identity = lambda row: tuple(row[k] for k in pk)
            existing = {
                identity(vars(obj)): obj for obj in db.session.scalars(db.select(model))
            }
            seen = set()
            for raw in data[key]:
                if set(raw) != set(model.__table__.columns.keys()):
                    raise ValueError(f"Bad {key} fields")
                row = raw.copy()
                if "day" in row:
                    row["day"] = date.fromisoformat(row["day"])
                uid = identity(row)
                if uid in seen:
                    raise ValueError(f"Duplicate {key}")
                seen.add(uid)
                obj = existing.get(uid)
                if obj is None:
                    db.session.add(model(**row))
                else:
                    for field, value in row.items():
                        setattr(obj, field, value)
            if model in (Fight, Round, Event, Ranking) and not existing.keys() <= seen:
                raise ValueError("Feed is missing previously imported rows")
            db.session.flush()
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
