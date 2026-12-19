import json
from pathlib import Path
import unittest
from history import atlas


class Titles(unittest.TestCase):
    def test_defense_evidence(self):
        folder = Path(__file__).resolve().parents[1] / "frontend/app"
        verified = json.loads((folder / "defenses.json").read_text())
        sources = json.loads((folder / "titleSources.json").read_text())
        bouts = {t["id"]: t for t in atlas()["titles"]}
        for uid, day in verified.items():
            self.assertTrue(bouts[uid]["winner"])
            self.assertEqual(bouts[uid]["day"], day)
        for uid, entry in sources.items():
            self.assertTrue(bouts[uid]["winner"])
            self.assertTrue(entry["source"].startswith("https://www.ufc.com/"))
        self.assertEqual(sources["fa4b3f5ce8055921"]["value"], "New champion")
        for bout in bouts.values():
            if bout["repeat"] and bout["day"] <= "2026-12-12":
                self.assertTrue(bout["id"] in sources or bout["id"] in verified)
