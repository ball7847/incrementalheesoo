import json
from pathlib import Path
import unittest
from decimal import Decimal

from balance.automation_policy_compare import compare_automation_policies


class AutomationPolicyCompareTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "balance/examples/automation-lifecycle-two-policy.json"
        self.spec = json.loads(path.read_text(encoding="utf-8"))

    def test_explicit_lifecycle_times_and_effect(self):
        report = compare_automation_policies(self.spec)
        record = report["automation_lifecycle"]["auto"]
        self.assertEqual(record["unlock_at"], Decimal(2))
        self.assertEqual(record["purchase_at"], Decimal(2))
        self.assertEqual(record["activation_at"], Decimal(2))
        self.assertEqual(record["first_effect_at"], Decimal(4))
        self.assertEqual(record["executed_action_count"], 2)
        self.assertFalse(record["no_effect_within_horizon"])
        self.assertEqual(report["with_minus_without"]["action_levels"]["miner"], 2)
        self.assertFalse(report["automatic_balance_ready"])
        self.assertIsNone(report["observed_manual_operations_saved"])

    def test_censored_short_horizon(self):
        self.spec["duration"] = "2"
        report = compare_automation_policies(self.spec)
        auto = report["automation_lifecycle"]["auto"]
        self.assertIsNone(auto["first_effect_at"])
        self.assertTrue(auto["no_effect_within_horizon"])

    def test_invalid_schema_rejected(self):
        self.spec["unknown"] = 1
        with self.assertRaises(ValueError):
            compare_automation_policies(self.spec)


if __name__ == "__main__":
    unittest.main()
