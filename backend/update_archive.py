"""Refresh the redistributable CSV snapshot in an isolated CI checkout."""
import gzip
import json
import os
import re
import shutil
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import history

REPO = "Greco1899/scrape_ufc_stats"
ROOT = history.ROOT


def fetch(url):
    headers = {"User-Agent": "Roundbook-archive"}
    parsed_url = urlsplit(url)
    if (
        parsed_url.scheme == "https"
        and parsed_url.hostname == "api.github.com"
        and (token := os.environ.get("GITHUB_TOKEN"))
    ):
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request(url, headers=headers), timeout=60) as response:
        return response.read()


def validate(old, new):
    for key in ("fighters", "events", "bouts", "rounds"):
        if not old[key].keys() <= new[key].keys():
            raise ValueError(f"Lost {key}. Review upstream changes.")
    if new["coverage"]["last"] > date.today().isoformat():
        raise ValueError("Future results")
    if any(not card["fights"] for card in new["events"].values()):
        raise ValueError("Empty card")
    for uid, bout in old["bouts"].items():
        if new["bouts"][uid]["ids"] != bout["ids"]:
            raise ValueError("Athlete identity changed")


def update(source=None):
    before = history.archive()
    manifest = ROOT / "revision.json"
    rev = json.loads(manifest.read_text())["commit"] if source else json.loads(
        fetch(f"https://api.github.com/repos/{REPO}/commits/HEAD")
    )["sha"]
    if not re.fullmatch("[a-f0-9]{40}", rev):
        raise ValueError("Bad source revision")
    if not source and rev == json.loads(manifest.read_text())["commit"]:
        return
    with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
        stage = Path(tmp)
        if source:
            for file in source.glob("ufc_*.csv.gz"):
                shutil.copy(file, stage)
        else:
            base = f"https://raw.githubusercontent.com/{REPO}/{rev}/"
            if fetch(base + "LICENSE").strip() != (ROOT / "LICENSE").read_bytes().strip():
                raise ValueError("Review archive licensing")
            for table in ("event_details", "fight_results", "fighter_details", "fighter_tott", "fight_stats"):
                name = "ufc_" + table
                raw = fetch(base + name + ".csv")
                if table == "fight_stats":
                    header, *lines = raw.splitlines(keepends=True)
                    size = (len(lines) + 3) // 4
                    for i in range(4):
                        part = header + b"".join(lines[i*size:(i+1)*size])
                        (stage / f"{name}_{i+1}.csv.gz").write_bytes(gzip.compress(part, mtime=0))
                else:
                    (stage / f"{name}.csv.gz").write_bytes(gzip.compress(raw, mtime=0))
        try:
            history.ROOT = stage
            candidate = history.archive.__wrapped__()
            validate(before, candidate)
        finally:
            history.ROOT = ROOT
        print(candidate["coverage"])
        if source:
            return
        for file in stage.glob("*.gz"):
            os.replace(file, ROOT / file.name)
        manifest.write_text(json.dumps(dict(commit=rev, checked=date.today().isoformat())) + "\n")


if __name__ == "__main__":
    import sys
    update(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
