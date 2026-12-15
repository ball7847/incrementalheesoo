"""Exact-tick scheduled reset + automation integration tests (synthetic only)."""
import unittest
from decimal import Decimal

from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.model import build_model
from balance.structural_lifecycle import build_structure


class ScheduledAutomationResetTests(unittest.TestCase):
    def setUp(self):
        self.economy = build_model({
            "currencies": {
                "ore": {"initial": "0", "rate": "2"},
                "core": {"initial": "0", "rate": "0"},
            },
            "actions": {"miner": {"cost": {"ore": "4"},
                                   "max_level": 5,
                                   "production": {"ore": "1"}}},
        })
        self.structure = build_structure({
            "milestones": {"ready": {"requires": [
                {"type": "currency_at_least", "id": "ore", "value": "4"}],
                "effect": "flag_only"}},
            "layers": {"upper": {"requires": [
                {"type": "milestone_achieved", "id": "ready"}]}},
            "automations": {"auto": {"requires": [
                {"type": "layer_unlocked", "id": "upper"}],
                "cost": {"ore": "3"}, "operation": "purchase_action",
                "target": "miner", "interval": "1"}},
            "resets": {"rebirth": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "reset_currencies": ["ore"],
                "reset_actions": ["miner"],
                "reset_milestones": ["ready"], "reset_layers": ["upper"],
                "reset_automations": ["auto"],
                "reward_currency": "core", "reward_amount": 1,
            }},
        }, currencies=["ore", "core"], actions=["miner"])

    def test_reset_clears_automation_and_requires_reunlock(self):
        result = run_automation_lifecycle(
            self.economy, self.structure, "9", "1",
            reset_schedule=[{"time": "5", "id": "rebirth"}],
        )
        events = result["events"]
        initial_activation = [e for e in events if e["type"] == "automation_activation"]
        self.assertEqual([x["time"] for x in initial_activation],
                         [Decimal(2), Decimal(7)])
        self.assertEqual([x["time"] for x in events if x["type"] == "scheduled_reset"],
                         [Decimal(5)])
        self.assertEqual([x["time"] for x in events if x["type"] == "automation_unlock"],
                         [Decimal(2), Decimal(7)])
        self.assertEqual([x["time"] for x in events if x["type"] == "automatic_action"],
                         [Decimal(4), Decimal(9)])
        self.assertEqual(result["reset_counts"], {"rebirth": 1})
        self.assertEqual(result["state"]["balances"]["core"], Decimal(1))
        self.assertEqual(result["scheduled_reset_count"], 1)
        self.assertEqual(result["state"]["action_levels"]["miner"], 1)

    def test_unmet_reset_gate_does_not_mutate_external_structure(self):
        with self.assertRaises(ValueError):
            run_automation_lifecycle(
                self.economy, self.structure, "3", "1",
                reset_schedule=[{"time": "1", "id": "rebirth"}],
            )

    def test_reset_schedule_fail_closed(self):
        invalid = [
            [{"time": "1.5", "id": "rebirth"}],
            [{"time": "10", "id": "rebirth"}],
            [{"time": "3", "id": "missing"}],
            [{"time": "5", "id": "rebirth"}, {"time": "5", "id": "rebirth"}],
            [{"time": "6", "id": "rebirth"}, {"time": "5", "id": "rebirth"}],
            [{"time": "5", "id": "rebirth", "arbitrary_rule": "x"}],
        ]
        for schedule in invalid:
            with self.subTest(schedule=schedule), self.assertRaises(ValueError):
                run_automation_lifecycle(
                    self.economy, self.structure, "9", "1", reset_schedule=schedule)

    def test_unscheduled_declarations_have_no_effect(self):
        result = run_automation_lifecycle(
            self.economy, self.structure, "6", "1", reset_schedule=[])
        self.assertEqual(result["scheduled_reset_count"], 0)
        self.assertEqual(result["state"]["balances"]["core"], Decimal(0))
        self.assertFalse(any(e["type"] == "scheduled_reset" for e in result["events"]))


if __name__ == "__main__":
    unittest.main()
