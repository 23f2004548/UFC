import os
from unittest import TestCase
from unittest.mock import patch
from history import archive
from update_archive import fetch, validate


class UpdateTests(TestCase):
    @patch("update_archive.urlopen")
    def test_fetch_authenticates_only_github_api_requests(self, urlopen):
        urlopen.return_value.__enter__.return_value.read.return_value = b"response"
        with patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"}):
            fetch("https://api.github.com/repos/example/repo/commits/HEAD")
            api_request = urlopen.call_args.args[0]
            fetch("https://raw.githubusercontent.com/example/repo/main/data.csv")
            raw_request = urlopen.call_args.args[0]
            fetch("http://api.github.com/repos/example/repo/commits/HEAD")
            insecure_request = urlopen.call_args.args[0]

        self.assertIn("test-token", api_request.get_header("Authorization"))
        self.assertIsNone(raw_request.get_header("Authorization"))
        self.assertIsNone(insecure_request.get_header("Authorization"))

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
