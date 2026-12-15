"""Policy-relative payback: synthetic tests only, not source-game evidence."""
import json
import unittest
from pathlib import Path

from balance.investment_recovery import investment_recovery

ROOT = Path(__file__).resolve().parents[1]


class InvestmentRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "balance/examples/investment-recovery-economy.json").read_text())
        self.policies = json.loads((ROOT / "balance/examples/investment-recovery-policies.json").read_text())

    def test_synthetic_exact_cash_recovery(self):
        result = investment_recovery(self.config, self.policies, "machine", "coins")
        self.assertEqual(result["status"], "cash_recovered_on_grid")
        self.assertEqual(str(result["purchase_time_game_seconds"]), "4")
        self.assertEqual(str(result["paid_cost"]), "4")
        self.assertEqual(str(result["cash_gap_at_purchase"]), "-4")
        self.assertEqual(str(result["rate_gap_at_purchase"]), "1")
        self.assertEqual(str(result["cash_recovery_time_game_seconds"]), "8")
        self.assertEqual(str(result["seconds_after_purchase"]), "4")
        self.assertFalse(result["original_runtime_verified"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_short_horizon_right_censors(self):
        self.config["simulation"]["duration"] = "6"
        result = investment_recovery(self.config, self.policies, "machine", "coins")
        self.assertEqual(result["status"], "not_recovered_within_horizon")
        self.assertIsNone(result["cash_recovery_time_game_seconds"])

    def test_missing_purchase_not_mistaken_for_recovery(self):
        self.policies["investor"]["mode"] = "idle"
        result = investment_recovery(self.config, self.policies, "machine", "coins")
        self.assertEqual(result["status"], "purchase_not_observed")
        self.assertIsNone(result["paid_cost"])

    def test_policy_validation(self):
        self.policies["investor"]["unrecognized"] = 1
        with self.assertRaises(ValueError):
            investment_recovery(self.config, self.policies, "machine", "coins")

    def test_unknown_currency_rejected(self):
        with self.assertRaises(ValueError):
            investment_recovery(self.config, self.policies, "machine", "shards")

    def test_named_policies_distinct(self):
        self.policies["investor"]["name"] = "save"
        with self.assertRaises(ValueError):
            investment_recovery(self.config, self.policies, "machine", "coins")


if __name__ == "__main__":
    unittest.main()
