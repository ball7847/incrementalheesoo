"""Two-sided target timing and strict source/provenance gates."""
import json
import unittest
from pathlib import Path

from balance.target_windows import target_window_design

ROOT = Path(__file__).resolve().parents[1]


class TargetWindowTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "balance/examples/target-window-economy.json").read_text())
        self.variant = json.loads((ROOT / "balance/examples/target-window-policies.json").read_text())
        self.axes = {"/currencies/coins/rate": ("1", "3", 3),
                     "/milestones/first/threshold": ("4", "6", 2)}

    def call(self, **kw):
        return target_window_design(self.config, self.variant["goals"], self.axes,
                                    self.variant["policies"], tolerance="0", **kw)

    def test_exact_target_all_policies_and_half_tick(self):
        result = self.call(verify_half_step=True)
        self.assertEqual(result["candidate_count"], 6)
        self.assertEqual(result["qualified_candidate_count"], 1)
        best = result["best_qualified_sample"]
        self.assertEqual(str(best["values"]["/currencies/coins/rate"]), "1")
        self.assertEqual(str(best["values"]["/milestones/first/threshold"]), "4")
        self.assertTrue(best["all_half_step_policies_within_target_windows"])
        self.assertEqual(str(best["policy_results"]["idle"]["times"]["first"]), "4")
        self.assertEqual(str(best["policy_results"]["idle"]["times"]["second"]), "8")
        self.assertFalse(result["automatic_balance_ready"])

    def test_too_fast_is_not_a_pass(self):
        result = self.call()
        fast = next(row for row in result["candidates"]
                    if row["values"]["/currencies/coins/rate"] == 3)
        self.assertFalse(fast["all_policies_within_target_windows"])
        self.assertTrue(all(x["observed_all"] for x in fast["policy_results"].values()))

    def test_policy_changes_do_not_false_qualify(self):
        self.variant["policies"][1] = {"name": "spend", "mode": "priority",
                                        "priority": ["booster"]}
        result = self.call()
        self.assertEqual(result["qualified_candidate_count"], 0)
        self.assertIsNone(result["best_qualified_sample"])

    def test_reject_unbounded_tolerance(self):
        with self.assertRaises(ValueError):
            target_window_design(self.config, self.variant["goals"], self.axes,
                                 self.variant["policies"], tolerance="1.1")

    def test_reject_cost_budget(self):
        with self.assertRaises(ValueError):
            self.call(max_total_ticks=50)

    def test_event_goal_cycle_contract_reused(self):
        self.config["prestiges"] = {
            "ascend": {"currency": "coins", "threshold": "4",
                       "reward": "shards", "exponent": "1",
                       "reset_currencies": ["coins"]}}
        self.config["currencies"]["shards"] = {}
        self.variant["goals"] = {"cycle:ascend#1": "4"}
        self.variant["policies"] = [{"name": "resets", "mode": "priority", "priority": ["ascend"]},
                                    {"name": "manual-resets", "mode": "manual", "priority": ["ascend"],
                                     "manual_interval": "1"}]
        output = self.call()
        self.assertEqual(output["candidate_count"], 6)
        self.assertIn("cycle:ascend#1", output["target_times_game_seconds"])


if __name__ == "__main__":
    unittest.main()
