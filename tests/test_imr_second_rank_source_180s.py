"""Regression: original pinned IMR second Rank DOM purchase and 100s reference."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "games/imr/second-rank-180s-summary.json"
FIRST = ROOT / "games/imr/rank-muscler-dom-100s-summary.json"


class IMRSecondRankSourceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SOURCE.read_text(encoding="utf8"))
        cls.first = json.loads(FIRST.read_text(encoding="utf8"))

    def test_source_identity_and_scope(self):
        d = self.data
        self.assertEqual(d["version_id"], self.first["version_id"])
        self.assertEqual(d["source_sha256_files_checked"], 46)
        self.assertEqual(d["horizon_game_seconds"], 180)
        self.assertEqual(d["model_level"], "M2")
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["normal_human_play_verified"])

    def test_four_independent_first_100s_paths(self):
        original = {p["policy"]: p for p in self.first["policies"]}
        rows = {p["policy"]: p for p in self.data["policies"]}
        self.assertEqual(set(rows), {"rank3-hold","rank3-buy","rank5-hold","rank5-buy"})
        for amount in (3,5):
            ref = original[f"rank-muscler-{amount}"]
            for action in ("hold","buy"):
                with self.subTest(amount=amount,action=action):
                    p = rows[f"rank{amount}-{action}"]
                    self.assertEqual(p["firstRankAt"], ref["rankBoughtAt"])
                    self.assertEqual(p["at100"], ref["final"])
                    self.assertEqual(p["counts"]["muscler"], amount)

    def test_original_rank2_purchases_and_muscler_reset(self):
        rows = {p["policy"]: p for p in self.data["policies"]}
        for amount in (3,5):
            hold = rows[f"rank{amount}-hold"]
            buy = rows[f"rank{amount}-buy"]
            self.assertEqual(hold["secondRankCanAt"], 100.05)
            self.assertEqual(buy["secondRankCanAt"], 100.05)
            self.assertIsNone(hold["secondRankAt"])
            self.assertEqual(buy["secondRankAt"], 100.05)
            self.assertEqual(buy["counts"]["rank"], 2)
            self.assertEqual(buy["final"]["rank"], "2")
            self.assertEqual(buy["final"]["muscler"], "0")
            self.assertEqual(hold["final"]["rank"], "1")
            self.assertEqual(hold["final"]["muscler"], str(amount))
            self.assertGreater(float(hold["final"]["mass"]),float(buy["final"]["mass"]))
        self.assertAlmostEqual(float(rows["rank3-buy"]["final"]["mass"]),float(rows["rank5-buy"]["final"]["mass"]),delta=1e-8)


if __name__ == "__main__":
    unittest.main()
