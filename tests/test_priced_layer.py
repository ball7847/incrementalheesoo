import unittest
from decimal import Decimal
from balance.model import build_model
from balance.structural_lifecycle import build_structure, new_structure_state, apply_structure_event
from balance.automation_lifecycle_runtime import run_automation_lifecycle


class PricedLayerTests(unittest.TestCase):
    def setup_models(self, paid=True):
        economy = build_model({
            "currencies": {"ore": {"rate": "2"}},
            "actions": {"miner": {"cost": {"ore": "4"}, "production": {"ore": "1"}}},
        })
        layer = {"requires": [{"type": "milestone_achieved", "id": "ready"}]}
        if paid:
            layer["cost"] = {"ore": "5"}
        structure = build_structure({
            "milestones": {"ready": {
                "requires": [{"type": "currency_at_least", "id": "ore", "value": "4"}],
                "effect": "flag_only"}},
            "layers": {"upper": layer},
            "automations": {"auto": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "operation": "purchase_action", "target": "miner",
                "cost": {"ore": "1"}, "interval": "1"}},
        }, currencies=["ore"], actions=["miner"])
        return economy, structure

    def test_paid_layer_changes_automation_activation(self):
        economy, structure = self.setup_models()
        result = run_automation_lifecycle(economy, structure, "5", "1")
        by_type = {}
        for event in result["events"]:
            by_type.setdefault(event["type"], []).append(event["time"])
        self.assertEqual(by_type["milestone"], [Decimal(2)])
        self.assertEqual(by_type["layer_purchase"], [Decimal(3)])
        self.assertEqual(by_type["layer_unlock"], [Decimal(3)])
        self.assertEqual(by_type["automation_activation"], [Decimal(3)])
        self.assertEqual(by_type["automatic_action"][0], Decimal(5))

    def test_free_layer_remains_backward_compatible(self):
        economy, structure = self.setup_models(paid=False)
        result = run_automation_lifecycle(economy, structure, "4", "1")
        self.assertFalse(any(x["type"] == "layer_purchase" for x in result["events"]))
        self.assertEqual([x["time"] for x in result["events"]
                          if x["type"] == "layer_unlock"], [Decimal(2)])

    def test_paid_layer_requires_affordable_transaction(self):
        _, model = self.setup_models()
        state = new_structure_state(balances={"ore": 4}, action_levels={"miner": 0})
        state["milestones"].add("ready")
        with self.assertRaises(ValueError):
            apply_structure_event(model, state, "layers", "upper")
        state["balances"]["ore"] = Decimal(5)
        after = apply_structure_event(model, state, "layers", "upper")
        self.assertIn("upper", after["layers"])
        self.assertEqual(after["balances"]["ore"], 0)
        self.assertEqual(state["balances"]["ore"], 5)

    def test_invalid_layer_costs_rejected(self):
        for candidate in ({"unknown": 2}, {"ore": "-1"},
                          {"ore": 0}, {"ore": 0.5}):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                build_structure({"layers": {"upper": {"cost": candidate}}},
                                currencies=["ore"], actions=[])


if __name__ == "__main__":
    unittest.main()
