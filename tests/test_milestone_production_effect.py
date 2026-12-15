import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class MilestoneProductionEffectTests(unittest.TestCase):
    def economy(self):
        return build_model({"currencies": {
            "ore": {"initial": 0, "rate": 1},
            "gem": {"initial": 0, "rate": 0}}})

    def structure(self, *, effect=None, second=False, reset=False):
        if effect is None:
            effect = {"type": "production_multiplier", "currency": "ore", "factor": "2"}
        raw = {"milestones": {
            "m": {"requires": [
                {"type": "currency_at_least", "id": "ore", "value": 3}],
                "effect": effect}}}
        if second:
            raw["milestones"]["m2"] = {"requires": [
                {"type": "milestone_achieved", "id": "m"}],
                "effect": {"type": "production_multiplier", "currency": "ore", "factor": "3"}}
        if reset:
            raw["resets"] = {"r": {
                "requires": [{"type": "milestone_achieved", "id": "m"}],
                "reset_currencies": ["ore"], "reset_actions": [],
                "reset_milestones": ["m"], "reward_currency": "gem",
                "reward_amount": 1}}
        return build_structure(raw, currencies=["ore", "gem"], actions=[])

    def test_milestone_applies_rate_after_same_tick_unlock(self):
        result = run_automation_lifecycle(self.economy(), self.structure(), "6", "1")
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(9))
        self.assertEqual([e["time"] for e in result["events"] if e["type"] == "milestone"],
                         [Decimal(3)])
        base = run_automation_lifecycle(
            self.economy(), self.structure(effect="flag_only"), "6", "1")
        self.assertEqual(base["state"]["balances"]["ore"], Decimal(6))

    def test_multiple_milestones_compound_in_declared_currency(self):
        result = run_automation_lifecycle(self.economy(), self.structure(second=True),
                                          "6", "1")
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(21))
        self.assertEqual(result["state"]["balances"]["gem"], Decimal(0))

    def test_reset_removes_milestone_production_effect(self):
        result = run_automation_lifecycle(
            self.economy(), self.structure(reset=True), "6", "1",
            reset_schedule=[{"time": "5", "id": "r"}])
        self.assertEqual(result["state"]["balances"]["ore"], Decimal(1))
        self.assertEqual(result["state"]["balances"]["gem"], Decimal(1))
        self.assertNotIn("m", result["state"]["milestones"])
        self.assertEqual(result["reset_counts"], {"r": 1})

    def test_unknown_or_nonpositive_effect_is_rejected(self):
        for effect in (
            {"type": "set_balance", "currency": "ore", "factor": 2},
            {"type": "production_multiplier", "currency": "missing", "factor": 2},
            {"type": "production_multiplier", "currency": "ore", "factor": 0},
            {"type": "production_multiplier", "currency": "ore", "factor": -2},
            {"type": "production_multiplier", "currency": "ore", "factor": 0.5},
        ):
            with self.subTest(effect=effect), self.assertRaises(ValueError):
                self.structure(effect=effect)


if __name__ == "__main__":
    unittest.main()
