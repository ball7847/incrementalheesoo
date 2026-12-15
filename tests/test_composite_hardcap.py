"""Differential hardcap tests: two independent algorithms, same original events."""
import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class CompositeHardcapTests(unittest.TestCase):
    def compare(self, *, cap="14", rate="2", layer_cost="7",
                auto_cost="2", interval="3", reset=False, duration="40"):
        model = build_model({
            "currencies": {
                "ore": {"initial": "0", "rate": rate, "cap": cap},
                "core": {"initial": "0", "rate": "0"}},
            "actions": {"miner": {"cost": {"ore": "3"},
                                  "production": {"ore": "1"},
                                  "max_level": 2}},
        })
        raw = {
            "milestones": {
                "m": {"requires": [
                    {"type": "currency_at_least", "id": "ore", "value": "4"}],
                    "effect": {"type": "production_multiplier",
                               "currency": "ore", "factor": "2"}},
            },
            "layers": {"L": {"requires": [
                {"type": "milestone_achieved", "id": "m"}],
                "cost": {"ore": layer_cost}}},
            "automations": {"auto": {"requires": [
                {"type": "layer_unlocked", "id": "L"}],
                "operation": "purchase_action", "target": "miner",
                "cost": {"ore": auto_cost}, "interval": interval}},
        }
        resets = []
        if reset:
            raw["resets"] = {"r": {
                "requires": [{"type": "layer_unlocked", "id": "L"}],
                "reset_currencies": ["ore"],
                "reset_actions": ["miner"],
                "reset_milestones": ["m"], "reset_layers": ["L"],
                "reset_automations": ["auto"],
                "reward_currency": "core", "reward_amount": 1}}
            resets = [{"time": "15", "id": "r"}]
        structure = build_structure(
            raw, currencies=list(model.currencies), actions=list(model.actions))
        base = run_automation_lifecycle(
            model, structure, duration, "1",
            accelerated=False, reset_schedule=resets,
            checkpoint_times=["0", "5", "20", duration])
        fast = run_automation_lifecycle(
            model, structure, duration, "1",
            accelerated=True, reset_schedule=resets,
            checkpoint_times=["0", "5", "20", duration])
        for key in ("events", "state", "checkpoint_snapshots",
                    "trigger_attempts", "executed_actions",
                    "reset_counts", "unlocked_automations"):
            self.assertEqual(base[key], fast[key], key)
        self.assertLessEqual(fast["tick_evaluations"], base["tick_evaluations"])
        return fast

    def test_cap_boundary_under_production_and_automatic_purchases(self):
        result = self.compare()
        self.assertIn("hardcap", [x["type"] for x in result["events"]])
        self.assertLessEqual(result["state"]["balances"]["ore"], Decimal(14))

    def test_post_reset_cap_can_be_reached_again(self):
        result = self.compare(reset=True, interval="10", auto_cost="100",
                              cap="14", layer_cost="7", duration="40")
        caps = [x for x in result["events"] if x["type"] == "hardcap"]
        self.assertGreaterEqual(len(caps), 2)
        self.assertEqual(result["reset_counts"], {"r": 1})

    def test_parameterized_differential(self):
        for cap in ("8", "11", "17", "40"):
            for rate in ("0", "0.5", "2"):
                for layer_cost in ("1", "7", "25"):
                    with self.subTest(cap=cap, rate=rate,
                                      layer_cost=layer_cost):
                        self.compare(cap=cap, rate=rate,
                                     layer_cost=layer_cost)

    def test_initially_at_cap(self):
        model = build_model({"currencies": {"ore": {
            "initial": "4", "rate": "1", "cap": "4"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        result = run_automation_lifecycle(
            model, structure, "1000000", "1",
            accelerated=True, max_ticks=1000000)
        self.assertEqual(result["events"],
                         [{"time": Decimal(0), "type": "hardcap", "id": "ore"}])
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(4))
        self.assertGreater(result["fixed_ticks_avoided"], 999000)

    def test_zero_cap_remains_zero(self):
        model = build_model({"currencies": {"ore": {
            "initial": "0", "rate": "1", "cap": "0"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        result = run_automation_lifecycle(model, structure, "10", "1")
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(0))
        self.assertEqual(result["events"][0]["type"], "hardcap")


if __name__ == "__main__":
    unittest.main()
