"""Export only public historical statistics for static hosts."""
import gzip
import json
from pathlib import Path
from collections import defaultdict
from app import app
from history import archive, leaders, division
from explore import explore
from history import atlas

OUT = Path(__file__).resolve().parents[1] / "frontend/dist/data"


def save(name, value):
    raw = json.dumps(value, separators=(",", ":")).encode()
    (OUT / (name + ".bin")).write_bytes(gzip.compress(raw, mtime=0))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data = archive()
    with app.test_client() as client:
        save("overview", client.get("/api/history/overview").get_json())
    save("leaders", leaders())
    save("explore", explore())
    save("atlas", atlas())
    for kind in ["fighters", "events", "fight"]:
        groups = defaultdict(dict)
        index = []
        for uid, item in data["bouts" if kind == "fight" else kind].items():
            bucket = sum(map(ord, uid)) % 32
            if kind == "fight":
                groups[bucket][uid] = dict(bout=item, rounds=data["rounds"].get(uid, []))
                continue
            groups[bucket][uid] = dict(item=item, coverage=data["coverage"])
            fights = item["fights"]
            row = {k: item[k] for k in ("id", "day", "name", "W", "L", "D", "NC", "location", "bio", "divisions", "form") if k in item}
            row["count"] = len(fights)
            row["filters"] = sorted(set((b["day"][:4], division(b["division"])) for b in fights))
            if kind == "events":
                row["pairing"] = fights[0]["ids"]
                row["names"] = " ".join(" ".join(b["names"]) for b in fights)
            index.append(row)
        if index:
            save(kind, dict(items=index, coverage=data["coverage"]))
        for bucket, group in groups.items():
            save(f"{kind}-{bucket}", group)
