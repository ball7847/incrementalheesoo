"""Explicit reset scope/conditional keep across currency, actions, layer and automation."""
import unittest
from decimal import Decimal

from balance.structural_lifecycle import (
    apply_structure_event, build_structure, new_structure_state,
    set_automation_active,
)


class ResetMatrixTests(unittest.TestCase):
    def _model(self, **extra):
        base = {
            "milestones": {"m": {"requires": [
                {"type": "currency_at_least", "id": "ore", "value": 5}],
                "effect": "flag_only"}},
            "layers": {"L2": {"requires": [
                {"type": "milestone_achieved", "id": "m"}]}},
            "automations": {"autobuy": {"requires": [
                {"type": "layer_unlocked", "id": "L2"}],
                "operation": "purchase_action", "target": "miner",
                "cost": {"ore": 1}, "interval": "1"}},
            "resets": {"R": {
                "requires": [{"type": "layer_unlocked", "id": "L2"}],
                "reset_currencies": ["ore"], "reset_actions": ["miner"],
                "reset_milestones": ["m"], "reset_layers": ["L2"],
                "reset_automations": ["autobuy"],
                "preserve_actions_if": {"miner": [
                    {"type": "reset_count_at_least", "id": "R", "value": 1}]},
                "reward_currency": "cores", "reward_amount": 1}},
        }
        base["resets"]["R"].update(extra)
        return build_structure(base, currencies=["ore", "cores"], actions=["miner"])

    def _ready(self, model):
        state = new_structure_state(
            balances={"ore": "10", "cores": "0"}, action_levels={"miner": 3})
        state = apply_structure_event(model, state, "milestones", "m")
        state = apply_structure_event(model, state, "layers", "L2")
        state = apply_structure_event(model, state, "automations", "autobuy")
        return set_automation_active(model, state, "autobuy", True)

    def test_first_reset_clears_all_explicit_targets(self):
        model = self._model()
        state = self._ready(model)
        state = apply_structure_event(model, state, "resets", "R")
        self.assertEqual(state["balances"], {"ore": Decimal(0), "cores": Decimal(1)})
        self.assertEqual(state["action_levels"]["miner"], 0)
        self.assertEqual(state["milestones"], set())
        self.assertEqual(state["layers"], set())
        self.assertEqual(state["purchased_automations"], set())
        self.assertEqual(state["active_automations"], set())
        self.assertEqual(state["reset_counts"]["R"], 1)

    def test_second_reset_keeps_action_using_pre_reset_count(self):
        model = self._model()
        first = apply_structure_event(model, self._ready(model), "resets", "R")
        first["balances"]["ore"] = Decimal(10)
        first["action_levels"]["miner"] = 7
        first = apply_structure_event(model, first, "milestones", "m")
        first = apply_structure_event(model, first, "layers", "L2")
        second = apply_structure_event(model, first, "resets", "R")
        self.assertEqual(second["action_levels"]["miner"], 7)
        self.assertEqual(second["reset_counts"]["R"], 2)

    def test_preserve_other_structural_state_conditionally(self):
        model = self._model(
            preserve_milestones_if={"m": [
                {"type": "currency_at_least", "id": "ore", "value": 5}]},
            preserve_layers_if={"L2": [
                {"type": "milestone_achieved", "id": "m"}]},
            preserve_automations_if={"autobuy": [
                {"type": "layer_unlocked", "id": "L2"}]},
        )
        first = self._ready(model)
        preserved = apply_structure_event(model, first, "resets", "R")
        self.assertIn("m", preserved["milestones"])
        self.assertIn("L2", preserved["layers"])
        self.assertIn("autobuy", preserved["active_automations"])

    def test_invalid_keep_target_is_rejected(self):
        with self.assertRaises(ValueError):
            self._model(preserve_actions_if={"nonexistent": []})
        with self.assertRaises(ValueError):
            self._model(reset_layers=["nonexistent"])
        with self.assertRaises(ValueError):
            self._model(preserve_automations_if={"autobuy": []},
                        reset_automations=[])


if __name__ == "__main__":
    unittest.main()
