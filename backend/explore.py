"""Shared event index for search, venue maps and title fight history."""
from functools import lru_cache
import re
from history import archive, history, division

TITLE = re.compile(r"^UFC (Interim )?((?:Women's )?(?:Strawweight|Flyweight|Bantamweight|Featherweight|Lightweight|Welterweight|Middleweight|Light Heavyweight|Heavyweight)) Title Bout$")


@history.get("/explore")
@lru_cache(maxsize=1)
def explore():
    events, titles = [], []
    for event in archive()["events"].values():
        events.append(dict(
            id=event["id"], name=event["name"], day=event["day"],
            location=event["location"],
            ids=list(dict.fromkeys(uid for b in event["fights"] for uid in b["ids"])),
        ))
        for b in event["fights"]:
            match = TITLE.fullmatch(b["division"])
            if not match:
                continue
            titles.append(dict(
                id=b["id"], ids=b["ids"], day=b["day"], name=event["name"],
                division=match[2], interim=bool(match[1]), method=b["method"],
                outcomes=b["outcomes"],
            ))
    return dict(events=events, titles=titles)
