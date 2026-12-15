import unittest
from decimal import Decimal

from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.model import build_model
from balance.structural_lifecycle import build_structure


class AutomationRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.economy = build_model({
            "currencies": {"ore": {"rate": "2"}},
            "actions": {"miner": {"cost": {"ore": "4"},
                                   "production": {"ore": "1"}, "max_level": 2}},
        })
        self.structure = build_structure({
            "milestones": {"m": {"requires": [
                {"type": "currency_at_least", "id": "ore", "value": 4}],
                "effect": "flag_only"}},
            "layers": {"upper": {"requires": [
                {"type": "milestone_achieved", "id": "m"}]}},
            "automations": {"auto": {"requires": [
                {"type": "layer_unlocked", "id": "upper"}],
                "cost": {"ore": "3"}, "operation": "purchase_action",
                "target": "miner", "interval": "1"}},
        }, currencies=["ore"], actions=["miner"])

    def test_unlock_purchase_activate_effect_are_distinct(self):
        result = run_automation_lifecycle(self.economy, self.structure, "6", "1")
        events = [(e["time"], e["type"]) for e in result["events"]]
        self.assertEqual(events[:5], [
            (Decimal(2), "milestone"),
            (Decimal(2), "layer_unlock"),
            (Decimal(2), "automation_unlock"),
            (Decimal(2), "automation_purchase"),
            (Decimal(2), "automation_activation"),
        ])
        actions = [e for e in result["events"] if e["type"] == "automatic_action"]
        self.assertEqual([a["time"] for a in actions], [Decimal(4), Decimal(5)])
        self.assertEqual(result["state"]["action_levels"]["miner"], 2)
        self.assertEqual(result["executed_actions"]["auto"], 2)
        self.assertEqual(result["trigger_attempts"]["auto"], 4)
        self.assertEqual(result["automatic_actions_executed_total"], 2)
        self.assertIsNone(result["automation_manual_actions_replaced"])
        self.assertFalse(result["manual_replacement_proven"])

    def test_unaffordable_or_disabled_auto_purchase(self):
        result = run_automation_lifecycle(
            self.economy, self.structure, "3", "1", auto_purchase=False)
        self.assertIn("auto", result["unlocked_automations"])
        self.assertEqual(result["state"]["purchased_automations"], set())
        self.assertEqual(result["state"]["active_automations"], set())
        self.assertEqual(result["executed_actions"], {})

    def test_unactivated_automation_has_no_effect(self):
        result = run_automation_lifecycle(
            self.economy, self.structure, "6", "1", auto_activate=False)
        self.assertIn("auto", result["state"]["purchased_automations"])
        self.assertEqual(result["executed_actions"], {})

    def test_tick_and_reset_fail_closed(self):
        with self.assertRaises(ValueError):
            run_automation_lifecycle(self.economy, self.structure, "500", "0.01", max_ticks=10)
        with self.assertRaises(ValueError):
            run_automation_lifecycle(self.economy, self.structure, "6", "0.3")
        with self.assertRaises(ValueError):
            run_automation_lifecycle(self.economy, self.structure, "6", "2")
        with self.assertRaises(ValueError):
            run_automation_lifecycle(self.economy, {
                **self.structure, "resets": {"r": {}}}, "6", "1")


if __name__ == "__main__":
    unittest.main()
