"""IMR original 90s Rank/Muscler evidence: no broad ROI or full gameplay claims."""
import json
from pathlib import Path
import unittest

DATA=Path(__file__).resolve().parents[1]/"games/imr/rank-muscler-investment-90s-samples.json"

class ImrInvestmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(DATA.read_text(encoding="utf-8"))
        cls.policy={x["policy"]:x for x in cls.data["summary"]}

    def test_source_based_policy_scope(self):
        self.assertEqual(self.data["fps"],20)
        self.assertEqual(self.data["game_seconds"],90)
        self.assertFalse(self.data["normal_browser_crosscheck"])
        self.assertEqual(self.data["model_level"],"M2")
        self.assertEqual(len(self.policy),5)
        for trace in self.data["policies"]:
            self.assertEqual(len(trace["checkpoints"]),90)
            self.assertEqual(trace["checkpoints"][-1]["seconds"],90)

    def test_original_rank_muscler_events_and_crossover(self):
        idle=self.policy["idle"]
        baseline=self.policy["rank-only"]
        one=self.policy["rank-one-muscler"]
        three=self.policy["rank-three-muscler"]
        delayed=self.policy["rank-delayed10-three"]
        self.assertIsNone(idle["first_rank"])
        self.assertAlmostEqual(baseline["first_rank"],5.05)
        self.assertAlmostEqual(one["first_muscler"],15.05)
        self.assertAlmostEqual(three["muscler_level_3"],30.1)
        self.assertAlmostEqual(delayed["first_rank"],10)
        self.assertAlmostEqual(delayed["muscler_level_3"],35.05)
        self.assertAlmostEqual(one["first_mass_balance_crossover_vs_rank_only_seconds"],25.1)
        self.assertAlmostEqual(three["first_mass_balance_crossover_vs_rank_only_seconds"],38.45)
        self.assertIsNone(delayed["first_mass_balance_crossover_vs_rank_only_seconds"])
        self.assertGreater(float(three["final"]["mass"]),float(one["final"]["mass"]))
        self.assertGreater(float(one["final"]["mass"]),float(baseline["final"]["mass"]))
        self.assertEqual(three["final"]["mass_gain"],"4")

if __name__=="__main__":
    unittest.main()
