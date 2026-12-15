"""Regression: five-reset observed pacing and right-censored policies."""
import json
import unittest
from copy import deepcopy
from pathlib import Path

from balance.cycle_pacing import cycle_pacing_audit

ROOT = Path(__file__).resolve().parents[1]


class CyclePacingTests(unittest.TestCase):
    def setUp(self):
        self.economy = json.loads((ROOT / "balance/examples/five-cycle-economy.json").read_text())
        self.policies = json.loads((ROOT / "balance/examples/five-cycle-policies.json").read_text())

    def audit(self, **kwargs):
        return cycle_pacing_audit(self.economy, self.policies, prestige="ascend",
                                  currency="coins", **kwargs)

    def test_first_five_real_resets_and_zero_censoring(self):
        result = self.audit()
        policies = {item["name"]: item for item in result["policies"]}
        self.assertEqual(len(policies), 3)
        auto = policies["auto-reset"]
        self.assertEqual(auto["observed_reset_count"], 5)
        self.assertTrue(auto["all_requested_resets_observed"])
        self.assertEqual(str(auto["resets"][0]["reset_time_game_seconds"]), "10")
        self.assertEqual(str(auto["resets"][0]["since_previous_reset_game_seconds"]), "10")
        self.assertIsNone(auto["resets"][0]["duration_ratio_to_previous"])
        self.assertEqual(auto["resets"][0]["reward"], 1)
        self.assertEqual(str(auto["resets"][0]["currency_balance_post_actions"]), "0")
        self.assertEqual(str(auto["resets"][0]["currency_rate_post_actions_per_second"]), "1.5")
        self.assertEqual(len(policies["manual-every-2s"]["resets"]), 5)
        self.assertEqual(policies["never-reset"]["observed_reset_count"], 0)
        self.assertEqual(policies["never-reset"]["censored_from_occurrence"], 1)
        self.assertEqual(policies["never-reset"]["resets"], [])
        self.assertFalse(result["original_runtime_verified"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_short_horizon_right_censor(self):
        self.economy["simulation"]["duration"] = "12"
        result = self.audit()
        by = {p["name"]: p for p in result["policies"]}
        self.assertEqual(by["auto-reset"]["censored_from_occurrence"], 2)
        self.assertFalse(by["auto-reset"]["all_requested_resets_observed"])

    def test_acceleration_flag_is_observed_not_guessed(self):
        result = self.audit(fast_ratio="0.99")
        auto = next(p for p in result["policies"] if p["name"] == "auto-reset")
        self.assertTrue(any(x["kind"] == "accelerated_vs_previous_cycle"
                            for x in auto["cycle_flags"]))
        self.assertTrue(all(x["cycle"] >= 3 for x in auto["cycle_flags"]))

    def test_validation_rejects_wrong_scope(self):
        with self.assertRaises(ValueError):
            self.audit(count=6)
        with self.assertRaises(ValueError):
            self.audit(fast_ratio="1")
        with self.assertRaises(ValueError):
            self.audit(slow_ratio="1")
        with self.assertRaises(ValueError):
            cycle_pacing_audit(self.economy, self.policies, prestige="ascend",\n                               currency="nonexistent")

    def test_exceed_tick_limit(self):
        self.economy["simulation"]["step"] = "0.001"
        with self.assertRaises(ValueError):
            self.audit()

    def test_policies_are_not_mutated(self):
        original = deepcopy(self.policies)
        self.audit(count=3)
        self.assertEqual(self.policies, original)


if __name__ == "__main__":
    unittest.main()
