from unittest import TestCase
from history import archive
from update_archive import validate


class UpdateTests(TestCase):
    def test_reject_lost_rounds(self):
        data = archive()
        with self.assertRaisesRegex(ValueError, "Lost rounds"):
            validate(data, dict(data, rounds={}))

    def test_reject_future_results(self):
        data = archive()
        with self.assertRaisesRegex(ValueError, "Future results"):
            validate(data, dict(data, coverage={"last": "2999-01-01"}))

    def test_profile_trend_matches_fight_center(self):
        data = archive()
        for fighter in data["fighters"].values():
            for fight in fighter["fights"]:
                totals = data["bouts"][fight["id"]].get("totals")
                if not totals:
                    self.assertNotIn("performance", fight)
                    continue
                for metric in ("sig", "td", "kd"):
                    self.assertEqual(
                        fight["performance"][metric],
                        totals[fight["side"]][metric],
                    )
