from unittest import TestCase
from explore import explore
from history import archive

class PhaseTwo(TestCase):
    def test_title_filters_and_map(self):
        index = explore()
        self.assertEqual(len(index["events"]), len(archive()["events"]))
        self.assertGreaterEqual(len(index["titles"]), 400)
        for title in index["titles"]:
            self.assertNotIn("Tournament", title["division"])
            self.assertNotIn("BMF", title["division"])
            self.assertIn(title["id"], archive()["bouts"])
        self.assertEqual(len([b for b in index["titles"] if "khabib-nurmagomedov" in b["ids"]]), 4)
