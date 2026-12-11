"""Check source-native first P11 purchase and two-Prestige model data contract."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT / "games/tpt/first-p11-two-prestige-samples.json"

class FirstP11GrowthCycleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TRACE.read_text(encoding="utf-8"))

    def test_source_declared_initial_values_and_policy_variants(self):
        data = self.data
        self.assertEqual(data["original_start_points"], "10")
        self.assertEqual(data["first_p11_cost"], "1")
        self.assertEqual(data["dt_seconds"], 0.5)
        self.assertEqual(data["horizon_seconds"], 25)
        self.assertEqual(data["model_level"], "M2")
        self.assertFalse(data["normal_browser_crosscheck"])
        self.assertEqual(len(data["policies"]), 5)
        for row in data["policies"]:
            self.assertEqual(row["first_prestige_seconds"], row["policy"]["firstAt"])
            self.assertEqual(row["events"][0]["prestigePoints"], "1")
            self.assertEqual(row["checkpoints"][-1]["at"], 25)

    def test_second_prestige_depends_on_buying_production_unlock(self):
        by = {row["policy"]["name"]: row for row in self.data["policies"]}
        for policy, expected in {
            "first0_buy0": 10, "first0_buy2": 12,
            "first0_buy5": 15, "first5_buy0": 15,
        }.items():
            with self.subTest(policy=policy):
                row = by[policy]
                self.assertEqual(row["second_prestige_seconds"], expected)
                self.assertEqual(row["final"]["pointsPerSecond"], "1")
                self.assertTrue(row["final"]["p11"])
        idle = by["first0_no_buy"]
        self.assertIsNone(idle["second_prestige_seconds"])
        self.assertIsNone(idle["p11_buy_seconds"])
        self.assertEqual(idle["final"]["pointsPerSecond"], "0")
        self.assertFalse(idle["final"]["p11"])

if __name__ == "__main__":
    unittest.main()
