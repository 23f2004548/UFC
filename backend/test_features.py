import unittest
from test_app import app, db, User, archive
from history import atlas


class FeatureTests(unittest.TestCase):
    def test_atlas(self):
        result = atlas()
        self.assertEqual(len(result["events"]), len(archive()["events"]))
        self.assertTrue(all(t["belt"] and "Tournament" not in t["belt"] for t in result["titles"]))
        self.assertTrue(any(t["repeat"] for t in result["titles"]))

    def test_access(self):
        with app.app_context():
            db.create_all()
        c = app.test_client()
        def send(path, data, method="PUT"):
            csrf = c.get("/api/session").json["csrf"]
            return c.open("/api/"+path, method=method, json=data, headers={"X-CSRFToken":csrf})
        path = "admin/title/" + atlas()["titles"][0]["id"]
        entry = {"value":"Defense", "source":"https://example.org/report"}
        self.assertEqual(send(path,entry).status_code,401)
        send("auth/register",dict(username="desk_test", password="temporary_credentials"),"POST")
        self.assertEqual(send(path,entry).status_code,403)
        with app.app_context():
            user = db.session.scalar(db.select(User).filter_by(username="desk_test"))
            user.admin = True
            db.session.commit()
        self.assertEqual(send(path,dict(entry,source="javascript:x")).status_code,400)
        self.assertEqual(send(path,entry).status_code,200)
        self.assertIn(entry,c.get("/api/editorial").json["edits"].values())
        self.assertEqual(send(path,{}, "DELETE").status_code,200)
        self.assertNotIn(entry,c.get("/api/editorial").json["edits"].values())
