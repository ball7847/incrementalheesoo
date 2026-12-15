import unittest
from decimal import Decimal

from balance.structural_lifecycle import (
    build_structure, new_structure_state, eligible,
    apply_structure_event, set_automation_active,
)


class StructuralLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.model = build_structure({
            "milestones": {"m": {"requires": [
                {"type": "currency_at_least", "id": "ore", "value": "10"}
            ], "effect": "flag_only"}},
            "layers": {"upper": {"requires": [
                {"type": "milestone_achieved", "id": "m"}]}},
            "automations": {"autobuy": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "operation": "purchase_action", "target": "miner",
                "interval": "2", "cost": {"ore": "3"}}},
            "resets": {"rebirth": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "reset_currencies": ["ore"], "reset_actions": ["miner"],
                "reward_currency": "cores", "reward_amount": "1",
                "preserve_if": {"ore": [
                    {"type": "reset_count_at_least", "id": "rebirth", "value": 1}
                ]}}},
        }, currencies=["ore", "cores"], actions=["miner"])
        self.start = new_structure_state(
            balances={"ore": "12", "cores": 0}, action_levels={"miner": 5})

    def test_unlock_purchase_activate_and_reset(self):
        with self.assertRaises(ValueError):
            apply_structure_event(self.model, self.start, "automations", "autobuy")
        state = apply_structure_event(self.model, self.start, "milestones", "m")
        state = apply_structure_event(self.model, state, "layers", "upper")
        state = apply_structure_event(self.model, state, "automations", "autobuy")
        self.assertEqual(state["balances"]["ore"], Decimal(9))
        self.assertNotIn("autobuy", state["active_automations"])
        state = set_automation_active(self.model, state, "autobuy", True)
        self.assertIn("autobuy", state["active_automations"])
        state = apply_structure_event(self.model, state, "resets", "rebirth")
        self.assertEqual(state["balances"]["ore"], 0)
        self.assertEqual(state["balances"]["cores"], 1)
        self.assertEqual(state["action_levels"]["miner"], 0)
        state["balances"]["ore"] = Decimal(7)
        again = apply_structure_event(self.model, state, "resets", "rebirth")
        self.assertEqual(again["balances"]["ore"], 7)
        self.assertEqual(again["balances"]["cores"], 2)
        self.assertEqual(again["reset_counts"]["rebirth"], 2)
        self.assertEqual(self.start["balances"]["ore"], 12)

    def test_reject_unsupported_effects_and_conditions(self):
        with self.assertRaises(ValueError):
            build_structure({"milestones": {"x": {"effect": "production_x10"}}},
                            currencies=["ore"], actions=[])
        with self.assertRaises(ValueError):
            build_structure({"layers": {"x": {"requires": [
                {"type": "javascript_eval", "id": "ore", "value": 1}]} }},
                            currencies=["ore"], actions=[])
        with self.assertRaises(ValueError):
            build_structure({"automations": {"a": {"operation": "prestige",
                "target": "miner", "interval": 1, "cost": {"ore": 1}}}},
                            currencies=["ore"], actions=["miner"])

    def test_no_free_activation(self):
        with self.assertRaises(ValueError):
            set_automation_active(self.model, self.start, "autobuy", True)

    def test_lock_and_one_time_milestone(self):
        self.assertFalse(eligible(self.start, self.model["layers"]["upper"]["requires"]))
        state = apply_structure_event(self.model, self.start, "milestones", "m")
        with self.assertRaises(ValueError):
            apply_structure_event(self.model, state, "milestones", "m")


if __name__ == "__main__":
    unittest.main()
