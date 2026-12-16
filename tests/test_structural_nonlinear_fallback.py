"""Fallback must never jump over a changing production-rate recurrence."""
import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class StructuralNonlinearFallbackTests(unittest.TestCase):
    def run_pair(self, economy, structure, duration, *, resets=None, manual=None,
                 checkpoints=None):
        args = {
            "reset_schedule": resets,
            "manual_action_schedule": manual,
            "checkpoint_times": checkpoints,
        }
        fixed = run_automation_lifecycle(economy, structure, duration, "1", **args)
        hybrid = run_automation_lifecycle(
            economy, structure, duration, "1", accelerated=True, **args)
        for key in ("events", "state", "checkpoint_snapshots",
                    "trigger_attempts", "executed_actions", "reset_counts"):
            self.assertEqual(fixed[key], hybrid[key], key)
        self.assertEqual(hybrid["fixed_ticks_avoided"], 0)
        self.assertEqual(hybrid["tick_evaluations"], fixed["tick_evaluations"])
        self.assertEqual(hybrid["evaluation_mode"],
                         "hybrid_with_nonlinear_fixed_tick_fallback")
        return hybrid

    def test_balance_growth_changes_own_rate_each_tick(self):
        model = build_model({
            "currencies": {"ore": {"initial": "0", "rate": "1"}},
            "boost_by_balance": {"ore": {"ore": "1"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        output = self.run_pair(model, structure, "5")
        self.assertEqual(output["state"]["balances"]["ore"], Decimal("6.1051"))
        self.assertEqual(output["nonlinear_fixed_tick_fallbacks"], 5)
        self.assertEqual(output["events"], [])

    def test_growth_boost_milestone_and_explicit_reset(self):
        model = build_model({
            "currencies": {"ore": {"rate": "1"}, "core": {"rate": "0"}},
            "boost_by_balance": {"ore": {"ore": "0.1"}}})
        structure = build_structure({
            "milestones": {"m": {
                "requires": [{"type": "currency_at_least", "id": "ore", "value": "2"}],
                "effect": {"type": "production_multiplier",
                           "currency": "ore", "factor": "2"}}},
            "resets": {"r": {
                "requires": [{"type": "milestone_achieved", "id": "m"}],
                "reset_currencies": ["ore"], "reset_actions": [],
                "reset_milestones": ["m"], "reward_currency": "core",
                "reward_amount": "1"}},
        }, currencies=["ore", "core"], actions=[])
        result = self.run_pair(
            model, structure, "6", resets=[{"time": "4", "id": "r"}],
            checkpoints=["2", "4", "6"])
        self.assertEqual(
            [x["time"] for x in result["events"] if x["type"] == "milestone"],
            [Decimal("2"), Decimal("6")])
        self.assertEqual(result["state"]["balances"]["core"], 1)
        self.assertEqual(result["checkpoint_snapshots"][1]["state"]["balances"]["ore"], 0)
        self.assertEqual(result["state"]["balances"]["ore"], Decimal("2.1"))

    def test_exact_softcap_transition_is_emitted(self):
        model = build_model({
            "currencies": {"ore": {"rate": "8",
                                    "softcap_start": "2",
                                    "softcap_power": "0.5"}},
            "actions": {"miner": {"cost": {"ore": "4"},
                                  "production": {"ore": "10"}}},
        })
        structure = build_structure({}, currencies=["ore"], actions=["miner"])
        result = self.run_pair(
            model, structure, "3", manual=[{"time": "1", "id": "miner"}])
        self.assertEqual(result["events"][0],
                         {"time": Decimal(0), "type": "softcap", "id": "ore"})
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(12))
        self.assertEqual(result["manual_purchases"], {"miner": 1})

    def test_nonlinear_fallback_honors_evaluation_limit(self):
        model = build_model({
            "currencies": {"ore": {"rate": 1}},
            "boost_by_balance": {"ore": {"ore": "0.1"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        with self.assertRaises(ValueError):
            run_automation_lifecycle(
                model, structure, "1000000", "1",
                max_ticks=999999, accelerated=True, max_evaluations=5)


if __name__ == "__main__":
    unittest.main()
