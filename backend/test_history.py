import unittest
from flask import Flask
from history import archive, history


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(history)
        self.c = app.test_client()

    def test_integrity(self):
        data = archive()
        coverage = data["coverage"]
        self.assertEqual(coverage["first"], "1993-11-12")
        self.assertGreaterEqual(coverage["last"], "2026-12-12")
        for field, minimum in (("bouts", 9048), ("events", 801), ("fighters", 2794)):
            self.assertEqual(coverage[field], len(data[field]))
            self.assertGreaterEqual(coverage[field], minimum)
        ids = set()
        for event in data["events"].values():
            self.assertTrue(event["fights"])
            for bout in event["fights"]:
                self.assertNotIn(bout["id"], ids)
                ids.add(bout["id"])
                self.assertNotEqual(*bout["ids"])
                self.assertIn(
                    bout["outcomes"], [("W", "L"), ("L", "W"), ("D", "D"), ("NC", "NC")]
                )
        self.assertEqual(len(ids), data["coverage"]["bouts"])
        self.assertEqual(
            sum(len(f["fights"]) for f in data["fighters"].values()), 2 * len(ids)
        )
        for f in data["fighters"].values():
            for outcome in ("W", "L", "D", "NC"):
                self.assertEqual(
                    f[outcome],
                    sum(b["outcomes"][b["side"]] == outcome for b in f["fights"]),
                )
            self.assertEqual(
                f["fights"], sorted(f["fights"], key=lambda b: b["day"], reverse=True)
            )

    def test_champions(self):
        for slug, record in [
            ("khabib-nurmagomedov", [13, 0, 0, 0]),
            ("jon-jones", [22, 1, 0, 1]),
            ("georges-st-pierre", [20, 2, 0, 0]),
        ]:
            f = self.c.get("/api/history/fighters/" + slug).json["item"]
            self.assertEqual([f[k] for k in ("W", "L", "D", "NC")], record)
        last = archive()["fighters"]["khabib-nurmagomedov"]["fights"][0]
        self.assertIn("Justin Gaethje", last["names"])
        self.assertEqual((last["round"], last["method"]), ("2", "Submission"))

    def test_event(self):
        event = self.c.get(
            "/api/history/events?q=UFC+1%3A+The+Beginning&year=1993"
        ).json["items"][0]
        bouts = self.c.get("/api/history/events/" + event["id"]).json["item"]["fights"]
        self.assertEqual(len(bouts), 8)
        self.assertEqual(sum("Royce Gracie" in b["names"] for b in bouts), 3)

    def test_search(self):
        self.assertEqual(
            self.c.get("/api/history/fighters?q=bruno+silva").json["total"], 2
        )
        self.assertEqual(self.c.get("/api/history/fighters/ari-vale").status_code, 404)
        self.assertEqual(self.c.get("/api/history/fighters?page=0").status_code, 400)
        self.assertEqual(
            len(self.c.get("/api/history/events?page=2").json["items"]), 20
        )

    def test_portraits_and_event_pairings(self):
        import json
        from pathlib import Path

        frontend = Path(__file__).resolve().parents[1] / "frontend"
        photos = json.loads((frontend / "app/portraits.json").read_text())
        self.assertTrue(set(photos).issubset(archive()["fighters"]))
        for photo in photos.values():
            self.assertTrue(photo["artist"] and photo["page"] and photo["license"])
            if "sheet" in photo:
                self.assertTrue(
                    (frontend / "public/portraits" / f'{photo["sheet"]}.webp').is_file()
                )
                self.assertIn(photo["slot"], range(64))
            else:
                self.assertTrue(
                    photo["url"].startswith(
                        (
                            "https://thumb.wikimedia.org/",
                            "https://upload.wikimedia.org/",
                        )
                    )
                )
        for e in self.c.get("/api/history/events").json["items"]:
            self.assertEqual(
                e["pairing"], archive()["events"][e["id"]]["fights"][0]["ids"]
            )
