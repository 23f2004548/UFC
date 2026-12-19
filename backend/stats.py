"""Resolve source rows only when both the event and the two athletes match."""

from collections import defaultdict, Counter
import re


def clock(value):
    if not re.fullmatch(r"\d+:\d\d", value):
        return None
    m, s = map(int, value.split(":"))
    return 60 * m + s if s < 60 else None


def line(row):
    metrics = {}
    for field, label in [
        ("SIG.STR.", "sig"),
        ("TOTAL STR.", "total"),
        ("TD", "td"),
        ("HEAD", "head"),
        ("BODY", "body"),
        ("LEG", "leg"),
        ("DISTANCE", "distance"),
        ("CLINCH", "clinch"),
        ("GROUND", "ground"),
    ]:
        raw = row[field].split(" of ")
        if len(raw) != 2 or not all(v.isdigit() for v in raw):
            return None
        landed, attempted = map(int, raw)
        if landed > attempted:
            return None
        metrics[label] = landed
        metrics[label + "Att"] = attempted
    for field, label in [("KD", "kd"), ("SUB.ATT", "sub"), ("REV.", "rev")]:
        if not row[field].removesuffix(".0").isdigit():
            return None
        metrics[label] = int(row[field].removesuffix(".0"))
    metrics["control"] = clock(row["CTRL"])
    return metrics


def total(lines):
    return {
        k: sum(r[k] for r in lines) if all(r[k] is not None for r in lines) else None
        for k in lines[0]
    }


def division(label):
    return re.sub(r"^(UFC |Interim )+| (Title )?Bout$", "", label).strip()


def enrich(people, events, rows, key, identity):
    nick = {r["URL"]: r["NICKNAME"] for r in rows("fighter_details")}
    bios = defaultdict(list)
    for r in rows("fighter_tott"):
        name = identity(
            r["FIGHTER"], "Middleweight" if r["WEIGHT"] == "185 lbs." else ""
        )
        bios[key(name)].append(
            {
                k.lower(): v
                for k, v in r.items()
                if k not in ("URL", "FIGHTER") and v not in ("", "--", "---")
            }
            | dict(nickname=nick.get(r["URL"], ""))
        )
    index = {}
    bouts = {}
    for e in events.values():
        for b in e["fights"]:
            bouts[b["id"]] = b
            index[e["name"], b.pop("pair")] = b
    grouped = defaultdict(dict)
    invalid = set()
    for r in rows("fight_stats"):
        b = index.get((r["EVENT"], r["BOUT"]))
        if not b or not r["ROUND"].startswith("Round "):
            continue
        uid = b["id"]
        name = identity(r["FIGHTER"], b["division"])
        if name not in b["names"]:
            continue
        pair = (int(r["ROUND"].split()[-1]), b["names"].index(name))
        if pair in grouped[uid]:
            invalid.add(uid)
        grouped[uid][pair] = line(r)
    rounds = {}
    for uid, parts in grouped.items():
        b = bouts[uid]
        n = int(b["round"])
        if (
            uid in invalid
            or len(parts) != 2 * n
            or not all(parts.get((i, j)) for i in range(1, n + 1) for j in (0, 1))
        ):
            continue
        rounds[uid] = [[parts[i, 0], parts[i, 1]] for i in range(1, n + 1)]
        b["totals"] = [total([p[j] for p in rounds[uid]]) for j in (0, 1)]
    for f in people.values():
        bio = bios[f["id"]]
        f["bio"] = bio[0] if len(bio) == 1 else {}
        history = f["fights"]
        for h in history:
            if "totals" in bouts[h["id"]]:
                line_stats = bouts[h["id"]]["totals"][h["side"]]
                h["performance"] = {k: line_stats[k] for k in ("sig", "td", "kd")}
            h.pop("pair", None)
        f["divisions"] = list(dict.fromkeys(division(h["division"]) for h in history))
        f["form"] = [h["outcomes"][h["side"]] for h in history[:5]]
        wins = [h for h in history if h["outcomes"][h["side"]] == "W"]
        f["ko"] = sum("KO" in h["method"] for h in wins)
        f["submission"] = sum(h["method"] == "Submission" for h in wins)
        f["decision"] = sum(h["method"].startswith("Decision") for h in wins)
        f["other"] = len(wins) - f["ko"] - f["submission"] - f["decision"]
        measured = [
            (bouts[h["id"]]["totals"], h["side"])
            for h in history
            if "totals" in bouts[h["id"]]
        ]
        f["measured"] = len(measured)
        f["stats"] = total([t[i] for t, i in measured]) if measured else {}
        if measured:
            opp = total([t[1 - i] for t, i in measured])
            s = f["stats"]
            for label, a, d in [
                ("accuracy", s["sig"], s["sigAtt"]),
                ("defense", opp["sigAtt"] - opp["sig"], opp["sigAtt"]),
                ("tdAccuracy", s["td"], s["tdAtt"]),
                ("tdDefense", opp["tdAtt"] - opp["td"], opp["tdAtt"]),
            ]:
                s[label] = round(100 * a / d, 1) if d else None
    return bouts, rounds
