"""Build a consistent season read model with a fixed number of queries."""

from collections import defaultdict
from itertools import groupby
import repository


def fields(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def ratio(n, d, scale=100):
    return round(n * scale / d, 1) if d else None


def record(history):
    results = [h["outcome"] for h in history]
    streak = [x for x in results if x != "NC"]
    run = next(groupby(streak), None)
    return dict(
        wins=results.count("W"),
        losses=results.count("L"),
        draws=results.count("D"),
        noContests=results.count("NC"),
        streak=f"{len(list(run[1]))}{run[0]}" if run else "—",
    )


def analytics(history):
    rows = [r for h in history for r in h["rounds"]]

    def total(key):
        return sum(r[key] for r in rows)

    seconds = total("seconds")
    landed, attempted = total("landed"), total("attempted")
    shots, takedowns = total("shots"), total("takedowns")
    return dict(
        landed=landed,
        attempted=attempted,
        shots=shots,
        takedowns=takedowns,
        slpm=ratio(landed, seconds, 60),
        absorbed=ratio(total("absorbed"), seconds, 60),
        accuracy=ratio(landed, attempted),
        defense=ratio(total("faced") - total("absorbed"), total("faced")),
        takedownAccuracy=ratio(takedowns, shots),
        takedownDefense=ratio(total("defended"), total("opponentShots")),
        pace=ratio(attempted, seconds, 60),
        seconds=seconds,
    )


def snapshot():
    people = {
        f.slug: dict(**fields(f), history=[], ranking=[]) for f in repository.fighters()
    }
    for rank in repository.rankings():
        people[rank.fighter]["ranking"].append(
            dict(day=rank.day.isoformat(), position=rank.position)
        )
    events = {
        e.slug: dict(fields(e), day=e.day.isoformat(), fights=[])
        for e in repository.events()
    }
    stats = defaultdict(lambda: defaultdict(dict))
    for row in repository.rounds():
        stats[row.fight][row.number][row.corner] = row
    for fight in repository.fights():
        event = events[fight.event]
        event["fights"].append(fields(fight))
        if fight.result == "scheduled":
            continue
        for side, other in [("red", "blue"), ("blue", "red")]:
            outcome = {"nc": "NC", "draw": "D"}.get(
                fight.result, "W" if fight.result == side else "L"
            )
            rounds = []
            for pair in stats[fight.slug].values():
                own, opp = pair[side], pair[other]
                rounds.append(
                    dict(
                        fields(own),
                        absorbed=opp.landed,
                        faced=opp.attempted,
                        defended=opp.shots - opp.takedowns,
                        opponentShots=opp.shots,
                    )
                )
            people[getattr(fight, side)]["history"].append(
                dict(
                    event=fight.event,
                    day=event["day"],
                    promotion=event["promotion"],
                    opponent=getattr(fight, other),
                    method=fight.method,
                    outcome=outcome,
                    rounds=rounds,
                )
            )
    for f in people.values():
        history = f["history"]
        ufc = [h for h in history if h["promotion"] == "UFC"]
        f.update(
            career=record(history),
            ufc=record(ufc),
            stats=analytics(history),
            ufcStats=analytics(ufc),
            rank=f["ranking"][0]["position"] if f["ranking"] else None,
        )
    for event in events.values():
        event["upcoming"] = any(f["result"] == "scheduled" for f in event["fights"])
    return dict(fighters=people, events=events, source="mock")


def summary(f):
    return {k: v for k, v in f.items() if k != "history"}


def replay(data):
    event = next(
        (e for e in data["events"].values() if e["fights"] and not e["upcoming"]), None
    )
    if not event:
        return None
    fight = event["fights"][0]
    red, blue = [data["fighters"][fight[k]] for k in ("red", "blue")]
    lines = [f'{red["name"]} vs {blue["name"]} · Opening bell']
    for h in red["history"]:
        if h["event"] == event["slug"] and h["opponent"] == blue["slug"]:
            for r in h["rounds"]:
                lines.append(
                    f'R{r["number"]} · {red["name"]} lands {r["landed"]} of {r["attempted"]} significant strikes.'
                )
                lines.append(
                    f'R{r["number"]} · {blue["name"]} responds with {r["absorbed"]} of {r["faced"]}.'
                )
            break
    result = fight["result"]
    winner = (
        data["fighters"][fight[result]]["name"]
        if result in ("red", "blue")
        else result.upper()
    )
    lines.append(f'Final · {winner} · {fight["method"]}')
    return dict(event=event["slug"], lines=lines, source="mock replay")
