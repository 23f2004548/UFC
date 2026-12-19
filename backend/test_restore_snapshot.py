import json
from pathlib import Path
import tempfile
import unittest
from restore_snapshot import restore


class Recovery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "staging.sqlite"
        self.data = dict(favorites=[["a", "b"]], picks=[["a", "2026-01-01", "b"]],
                         hidden=["x"], edits=[["title:t", "Defense", "https://www.ufc.com/"]])

    def test_round_trip_and_no_overwrite(self):
        payload = json.dumps(self.data)
        self.assertEqual(restore(payload, self.path), dict.fromkeys(self.data, 1))
        original = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            restore(payload, self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_incomplete_copy_removed(self):
        self.data["edits"] = [["invalid"]]
        with self.assertRaises(ValueError):
            restore(json.dumps(self.data), self.path)
        self.assertFalse(self.path.exists())
