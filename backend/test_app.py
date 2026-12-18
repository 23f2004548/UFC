import os
import unittest
import secrets
import asyncio
from unittest.mock import patch
import httpx

os.environ["DATABASE_URL"] = "sqlite://"
os.environ.pop("REDIS_URL", None)
from app import app, socket, frame
from models import db, Fight, Fighter, Round, User
from fixtures import season
from ingest import sync, fetch
from services import snapshot, ratio, record, analytics, replay
from sqlalchemy.exc import IntegrityError


class SeasonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.testing = True
        with app.app_context():
            db.create_all()
            sync(season())

    def setUp(self):
        self.client = app.test_client()

    def test_profile(self):
        response = self.client.get("/api/fighters/ari-vale")
        f = response.json["fighter"]
        self.assertEqual(response.json["source"], "mock")
        self.assertEqual(
            f["career"], dict(wins=12, losses=2, draws=1, noContests=0, streak="3W")
        )
        self.assertEqual(len(f["history"]), 15)
        self.assertEqual(f["ufc"]["wins"], 8)
        self.assertEqual(self.client.get("/api/fighters/missing").status_code, 404)

    def test_filters(self):
        self.assertEqual(self.client.get("/api/fighters?q=norTH").json["total"], 1)
        self.assertEqual(
            self.client.get("/api/fighters?division=Flyweight&size=2&page=3").json[
                "items"
            ][0]["rank"],
            5,
        )
        self.assertEqual(self.client.get("/api/fighters?page=-1").status_code, 400)
        self.assertEqual(
            self.client.get("/api/events/card-16").json["event"]["upcoming"], True
        )

    def test_sync_idempotent(self):
        with app.app_context():
            sync(season())
            self.assertEqual(db.session.query(Fight).count(), 102)
            self.assertEqual(db.session.query(Round).count(), len(season()["rounds"]))

    def test_bad_feed_rolls_back(self):
        with app.app_context():
            feed = season()
            feed["fighters"][0]["name"] = "Incorrect"
            feed["rounds"][0]["landed"] = 9999
            with self.assertRaises(IntegrityError):
                sync(feed)
            self.assertEqual(db.session.get(Fighter, "ari-vale").name, "Ari Vale")
            feed["rounds"].pop()
            with self.assertRaises(ValueError):
                sync(feed)

    def test_remote_adapter(self):
        def respond(request):
            self.assertEqual(request.headers["Authorization"], "Bearer demo")
            return httpx.Response(200, json=season())

        client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
        with patch.dict(
            os.environ,
            DEMO_FEED_URL="https://example.invalid/demo",
            DEMO_FEED_KEY="demo",
        ), patch("ingest.httpx.AsyncClient", return_value=client):
            self.assertEqual(asyncio.run(fetch()), season())
        with patch.dict(os.environ, DEMO_FEED_URL="http://example.invalid/demo"):
            with self.assertRaises(ValueError):
                asyncio.run(fetch())

    def test_query_count(self):
        from sqlalchemy import event

        with app.app_context():
            statements = []

            def collect(conn, cursor, sql, *args):
                statements.append(sql)

            event.listen(db.engine, "before_cursor_execute", collect)
            try:
                snapshot()
                self.assertEqual(len(statements), 5)
            finally:
                event.remove(db.engine, "before_cursor_execute", collect)

    def test_metrics(self):
        self.assertIsNone(ratio(1, 0))
        self.assertEqual(
            record([{"outcome": x} for x in ["W", "NC", "W", "D"]])["streak"], "2W"
        )
        row = dict(
            seconds=120,
            landed=6,
            attempted=12,
            absorbed=1,
            faced=4,
            defended=1,
            opponentShots=1,
            takedowns=0,
            shots=0,
        )
        result = analytics([dict(rounds=[row])])
        self.assertEqual(
            (result["slpm"], result["accuracy"], result["defense"]), (3, 50, 75)
        )
        self.assertIsNone(result["takedownAccuracy"])

    def test_replay(self):
        with app.app_context():
            script = replay(snapshot())
            self.assertTrue(script["lines"][-1].startswith("Final"))
            self.assertIn(frame(script)["lines"][0], script["lines"])
        for _ in range(2):
            client = socket.test_client(app)
            client.emit("watch")
            self.assertEqual(
                client.get_received()[0]["args"][0]["source"], "mock replay"
            )
            client.disconnect()

    def test_accounts(self):
        c = self.client
        path = "/api/favorites/ari-vale"
        info = dict(
            username="demo_user", password=secrets.token_urlsafe(18), admin=True
        )

        def send(url, data=None, method="POST"):
            csrf = c.get("/api/session").json["csrf"]
            return c.open(url, method=method, json=data, headers={"X-CSRFToken": csrf})

        self.assertEqual(c.post("/api/auth/register", json=info).status_code, 400)
        self.assertEqual(send(path, method="PUT").status_code, 401)
        self.assertFalse(send("/api/auth/register", info).json["user"]["admin"])
        self.assertEqual(send("/api/auth/register", info).status_code, 409)
        self.assertEqual(
            send(path, method="PUT").json["user"]["favorites"], ["ari-vale"]
        )
        self.assertEqual(send("/api/fighters/temp", {}, "PUT").status_code, 403)
        self.assertIsNone(send("/api/auth/logout").json["user"])
        self.assertEqual(
            send(
                "/api/auth/login", dict(info, password=secrets.token_hex(16))
            ).status_code,
            401,
        )
        self.assertEqual(
            send("/api/auth/login", info).json["user"]["favorites"], ["ari-vale"]
        )
        self.assertEqual(send(path, method="DELETE").json["user"]["favorites"], [])
        with app.app_context():
            user = db.session.scalar(db.select(User))
            self.assertNotEqual(user.password_hash, info["password"])
            user.admin = True
            db.session.commit()
        data = dict(
            name="Sample",
            division="Flyweight",
            country="India",
            nickname="",
            stance="Orthodox",
        )
        self.assertEqual(send("/api/fighters/temp", data, "PUT").status_code, 204)
        self.assertEqual(
            send("/api/fighters/temp", dict(data, name="Changed"), "PUT").status_code,
            204,
        )
        self.assertEqual(c.get("/api/fighters/temp").json["fighter"]["name"], "Changed")
        self.assertEqual(send("/api/fighters/temp", method="DELETE").status_code, 204)
        self.assertEqual(
            send("/api/fighters/ari-vale", method="DELETE").status_code, 409
        )
