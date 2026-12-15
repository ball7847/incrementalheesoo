import unittest
from decimal import Decimal

from balance.automation_ablation import audit_automation_ablation


class AutomationAblationTests(unittest.TestCase):
    def spec(self):
        return {
            "economy": {
                "currencies": {"ore": {"rate": "2"}},
                "actions": {"miner": {"cost": {"ore": "4"},
                                       "production": {"ore": 1},
                                       "max_level": 2}},
            },
            "structure": {
                "milestones": {"m": {"requires": [
                    {"type": "currency_at_least", "id": "ore", "value": "4"}],
                    "effect": "flag_only"}},
                "layers": {"upper": {"requires": [
                    {"type": "milestone_achieved", "id": "m"}]}},
                "automations": {"auto": {"requires": [
                    {"type": "layer_unlocked", "id": "upper"}],
                    "cost": {"ore": "3"}, "operation": "purchase_action",
                    "target": "miner", "interval": "1"}},
            },
            "duration": "6", "step": "1",
        }

    def test_with_minus_without_one_automation(self):
        report = audit_automation_ablation(self.spec())
        item = report["ablations"]["auto"]
        self.assertEqual(item["first_unlock"], Decimal(2))
        self.assertEqual(item["first_effect"], Decimal(4))
        self.assertEqual(item["executions"], 2)
        self.assertEqual(item["with_minus_without_action_levels"]["miner"], 2)
        self.assertEqual(item["classification"], "measurable_economic_difference")
        self.assertIsNone(item["human_manual_time_saved"])
        self.assertFalse(report["automatic_balance_ready"])

    def test_activated_but_no_effect_warning(self):
        spec = self.spec()
        spec["duration"] = "2"
        item = audit_automation_ablation(spec)["ablations"]["auto"]
        self.assertEqual(item["classification"], "purchased_but_no_action_within_horizon")
        self.assertIsNone(item["first_effect"])

    def test_reject_missing_automation(self):
        spec = self.spec()
        spec["structure"]["automations"] = {}
        with self.assertRaises(ValueError):
            audit_automation_ablation(spec)


if __name__ == "__main__":
    unittest.main()
