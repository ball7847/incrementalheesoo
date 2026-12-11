"""Prevent overclaiming and regressions in source-native 42s Shark investment analysis."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SharkEarlyInvestmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "games/shark/early-s1-extended-samples.json")
                              .read_text(encoding="utf-8"))
        cls.rows = {x["strategy"]: x for x in cls.data["summary"]}

    def test_three_equal_horizon_original_policies(self):
        self.assertEqual(self.data["game_time_seconds"], 42)
        self.assertEqual(self.data["frames_per_second"], 30)
        self.assertFalse(self.data["normal_play_verified"])
        self.assertFalse(self.data["independent_browser_crosscheck"])
        self.assertEqual(set(self.rows), {
            "level-only", "level-and-s1", "level-and-one-s1"})
        for row in self.data["trajectories"]:
            self.assertEqual(len(row["checkpoints"]), 42)
            self.assertEqual(row["checkpoints"][-1]["seconds"], 42)

    def test_first_s1_trajectory_and_balance_crossover(self):
        baseline = self.rows["level-only"]
        once = self.rows["level-and-one-s1"]
        repeated = self.rows["level-and-s1"]
        self.assertEqual(baseline["s1_purchase_count"], 0)
        self.assertEqual(once["s1_purchase_count"], 1)
        self.assertEqual(repeated["s1_purchase_count"], 18)
        self.assertEqual(baseline["first_level3"], once["first_level3"])
        self.assertEqual(once["first_level3"], repeated["first_level3"])
        self.assertAlmostEqual(once["first_s1"], 21.733333333333334)
        self.assertAlmostEqual(once["fish_balance_crossover_against_level_only_seconds"],
                               25.933333333333334)
        self.assertIsNone(repeated["fish_balance_crossover_against_level_only_seconds"])
        self.assertGreater(float(once["final"]["fish"]), float(baseline["final"]["fish"]))
        self.assertLess(float(repeated["final"]["fish"]), float(baseline["final"]["fish"]))
        self.assertAlmostEqual(
            float(once["final"]["fish_gain"])/float(baseline["final"]["fish_gain"]), 2)
        self.assertAlmostEqual(
            float(repeated["final"]["fish_gain"])/float(baseline["final"]["fish_gain"]), 19)


if __name__ == "__main__":
    unittest.main()
