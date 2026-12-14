"""Cross-game source policy portfolio is typed and unit-preserving."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "growth-models/native_browser_policy_portfolio.py"
SPEC = importlib.util.spec_from_file_location("native_browser_policy_portfolio", FILE)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class NativePolicyPortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual = mod.build()
        cls.expected = json.loads((ROOT / "growth-models/native-browser-policy-portfolio.json").read_text("utf-8"))
        cls.games = {g["game_id"]: g for g in cls.actual["games"]}

    def test_native_results_are_rederived(self):
        self.assertEqual(self.actual, self.expected)

    def test_only_four_scoped_original_games_and_16_policies(self):
        self.assertEqual(self.actual["game_count"], 4)
        self.assertEqual(self.actual["policy_count"], 16)
        self.assertEqual(set(self.games), {"shark", "tpt", "imr", "dd"})
        self.assertEqual({g: len(x["policy_rows"]) for g,x in self.games.items()},
                         {"shark": 2, "tpt": 3, "imr": 6, "dd": 5})

    def test_censored_target_events_preserved_as_null(self):
        self.assertIsNone(next(r for r in self.games["shark"]["policy_rows"] if r["policy_id"]=="save-shard")["goal_at_seconds"])
        self.assertIsNone(next(r for r in self.games["tpt"]["policy_rows"] if r["policy_id"]=="no-p11")["goal_at_seconds"])
        for g in self.actual["games"]:
            for r in g["policy_rows"]:
                self.assertEqual(r["goal_observed"],r["goal_at_seconds"] is not None)
                if not r["goal_observed"]:
                    self.assertEqual(r["right_censored_at_seconds"],g["horizon_seconds"])

    def test_only_comparable_100_and_600s_money_benchmarks(self):
        self.assertIsNone(self.games["shark"]["highest_ending_money_within_tested_policies"])
        self.assertIsNone(self.games["tpt"]["highest_ending_money_within_tested_policies"])
        self.assertEqual(self.games["imr"]["highest_ending_money_within_tested_policies"]["policy_id"],"rank-muscler-5")
        self.assertEqual(self.games["dd"]["highest_ending_money_within_tested_policies"]["policy_id"],"miner-reinvest")
        self.assertNotEqual(self.games["imr"]["currency_unit"],self.games["dd"]["currency_unit"])

    def test_source_limits_and_readiness_are_not_inflated(self):
        self.assertIs(self.actual["competing_goals_not_comparable_across_games"],True)
        self.assertIs(self.actual["human_play_time_verified"],False)
        self.assertEqual(self.actual["strict_auto_balance_ready_count"],0)
        for g in self.actual["games"]:
            self.assertIs(g["automatic_balance_ready"],False)
        self.assertIn("index.html differs",self.games["tpt"]["source_status"])
        self.assertIn("script.js differ",self.games["dd"]["source_status"])


if __name__ == "__main__":
    unittest.main()
