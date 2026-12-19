import unittest
from test_app import app, db


class RecoveryTests(unittest.TestCase):
    def test_recovery(self):
        with app.app_context():
            db.create_all()
        a, b = app.test_client(), app.test_client()
        creds = dict(username="recovery_case", password="local-test-only-123")

        def send(c, path, body):
            token = c.get("/api/session").json["csrf"]
            return c.post("/api/"+path, json=body, headers={"X-CSRFToken": token})

        self.assertEqual(send(a,"auth/register",creds).status_code,200)
        self.assertEqual(send(a,"recovery",dict(password="wrong")).status_code,403)
        code=send(a,"recovery",creds).json["code"]
        update=dict(creds, password="replacement-local-test", code=code)
        self.assertEqual(send(b,"auth/reset",dict(update,code=code+"abc")).status_code,400)
        self.assertEqual(send(b,"auth/reset",update).status_code,200)
        self.assertIsNone(a.get("/api/session").json["user"])
        self.assertEqual(send(b,"auth/reset",update).status_code,400)
        self.assertEqual(send(b,"auth/login",creds).status_code,401)
        self.assertEqual(send(b,"auth/login",update).status_code,200)
