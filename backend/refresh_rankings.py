"""Build a checked snapshot from UFC's two separate rankings tables."""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from bs4 import BeautifulSoup
from history import archive, key

SOURCE = "https://www.ufc.com/rankings"
TARGET = Path(__file__).resolve().parents[1] / "frontend/app/rankings.json"


def parse(html, today, fighters):
    soup = BeautifulSoup(html, "html.parser")
    result = {"checked": today.isoformat(), "source": SOURCE}

    def athlete(link, rank, change=""):
        name = link.get_text(strip=True).replace("’", "'").replace("ł", "l")
        uid = key(name)
        if uid not in fighters:
            raise ValueError(f"Review missing archive match for {name}")
        return dict(id=uid, rank=rank, change=change)

    for kind, selector in (("media", "block_1"), ("meta", "meta_rankings")):
        footer = soup.select_one(f'p[data-rankings-footer="{kind}"]')
        stamp = footer.get_text(strip=True).split("updated:")[-1].strip()
        weekday, month, number = stamp.split()
        day = datetime.strptime(
            f"{month[:3]} {number} {today.year}", "%b %d %Y"
        ).date()
        if day > today:
            day = day.replace(year=today.year - 1)
        if day.strftime("%A") != weekday.rstrip(",") or today - day > timedelta(days=60):
            raise ValueError(f"Check source date {stamp}")
        lists = {}
        for group in soup.select(f".view-display-id-{selector} .view-grouping"):
            title = group.h4.find(string=True).strip()
            rows = []
            for tr in group.select("tbody tr"):
                number, fighter, movement = tr.select("td")
                change = movement.get_text(strip=True)
                change = change.replace("Rank increased by", "↑").replace("Rank decreased by", "↓")
                rows.append(athlete(fighter.a, int(number.text), change))
            if len(rows) != 15 or rows[0]["rank"] != 1 or any(
                not 1 <= r["rank"] <= 15 for r in rows
            ):
                raise ValueError(f"Review {title} ranks")
            if "Pound-for-Pound" not in title:
                rows.insert(0, athlete(group.h5.a, "C"))
            if len({r["id"] for r in rows}) != len(rows):
                raise ValueError(f"Duplicate in {title}")
            lists[title] = rows
        if len(lists) != (13 if kind == "media" else 11):
            raise ValueError(f"Incomplete {kind} rankings")
        result[kind] = dict(updated=day.isoformat(), lists=lists)
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Provide a permitted local rankings HTML export")
    html = Path(sys.argv[1]).read_bytes()
    data = parse(html.decode("utf-8"), date.today(), archive()["fighters"])
    previous = json.loads(TARGET.read_text(encoding="utf-8"))
    history = previous.get("history", [])
    for system in ("media", "meta"):
        old, new = previous[system], data[system]
        if new["updated"] < old["updated"]:
            raise ValueError("Refusing older rankings")
        if new["updated"] > old["updated"]:
            history.append(dict(system=system, **old))
    data["history"] = history[-12:]
    tmp = TARGET.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(TARGET)
    print("Media", data["media"]["updated"], "Meta", data["meta"]["updated"])
