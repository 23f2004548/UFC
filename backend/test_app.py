import os
import secrets
import unittest

os.environ["DATABASE_URL"] = "sqlite://"
os.environ.pop("REDIS_URL", None)
from app import app
from models import User, db
from history import archive, leaders


class RealDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.testing = True
        with app.app_context():
            db.create_all()

    def setUp(self):
        self.c = app.test_client()

    def test_account(self):
        c = self.c

        def send(path, method="POST", data=None):
            token = c.get("/api/session").json["csrf"]
            return c.open(
                "/api/" + path, method=method, json=data, headers={"X-CSRFToken": token}
            )

        creds = dict(
            username="archive_test", password=secrets.token_hex(16), admin=True
        )
        path = "favorites/khabib-nurmagomedov"
        self.assertEqual(c.post("/api/auth/register", json=creds).status_code, 400)
        self.assertEqual(send(path, "PUT").status_code, 401)
        self.assertFalse(send("auth/register", data=creds).json["user"]["admin"])
        self.assertEqual(send("auth/register", data=creds).status_code, 409)
        self.assertEqual(send("favorites/missing", "PUT").status_code, 404)
        self.assertEqual(
            send(path, "PUT").json["user"]["favorites"], ["khabib-nurmagomedov"]
        )
        self.assertIsNone(send("auth/logout").json["user"])
        self.assertEqual(
            send("auth/login", data=creds).json["user"]["favorites"],
            ["khabib-nurmagomedov"],
        )
        self.assertEqual(send(path, "DELETE").json["user"]["favorites"], [])
        with app.app_context():
            self.assertNotEqual(
                db.session.scalar(db.select(User)).password_hash, creds["password"]
            )

    def test_bouts(self):
        a = archive()
        self.assertEqual(len(a["rounds"]), 9025)
        for uid, b in a["bouts"].items():
            if uid not in a["rounds"]:
                self.assertNotIn("totals", b)
                continue
            self.assertEqual(len(a["rounds"][uid]), int(b["round"]))
            for i, t in enumerate(b["totals"]):
                self.assertEqual(t["sig"], sum(r[i]["sig"] for r in a["rounds"][uid]))
                self.assertLessEqual(t["td"], t["tdAtt"])
        data = self.c.get("/api/history/fight/59eea37af7efb06c").json
        self.assertEqual(data["rounds"][0][0]["sig"], 23)
        self.assertEqual(data["bout"]["totals"][0]["sig"], 26)
        self.assertEqual(self.c.get("/api/history/fight/missing").status_code, 404)

    def test_record_book(self):
        a = archive()
        for row in leaders()["All divisions"]:
            f = a["fighters"][row["id"]]
            self.assertEqual(
                (row["bouts"], row["wins"], row["sig"]),
                (len(f["fights"]), f["W"], f["stats"].get("sig", 0)),
            )
        self.assertEqual(
            self.c.get("/api/history/fighters?q=khabib&division=Heavyweight").json[
                "total"
            ],
            0,
        )
        self.assertEqual(
            a["fighters"]["khabib-nurmagomedov"]["bio"]["stance"], "Orthodox"
        )

    def test_routes(self):
        for path in ["/api/events", "/api/fighters", "/api/fighters/unknown"]:
            self.assertEqual(self.c.get(path).status_code, 404)
        self.assertGreaterEqual(
            self.c.get("/api/history/overview").json["coverage"]["bouts"], 9048
        )
