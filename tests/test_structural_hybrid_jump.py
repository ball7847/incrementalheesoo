"""Differential verification: hybrid event jump vs existing exact fixed-tick path."""
import unittest
from decimal import Decimal

from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.model import build_model
from balance.structural_lifecycle import build_structure


class StructuralHybridJumpTests(unittest.TestCase):
    def models(self, *, interval="10", layer_cost="5",
               multiplier="2", reset=True):
        economy = build_model({
            "currencies": {
                "ore": {"initial": "0", "rate": "2"},
                "core": {"initial": "0", "rate": "0"},
            },
            "actions": {"miner": {
                "cost": {"ore": "4"}, "ratio": "2",
                "production": {"ore": "1"}, "max_level": 3}},
        })
        structure = {
            "milestones": {"ready": {
                "requires": [{"type": "currency_at_least", "id": "ore", "value": "4"}],
                "effect": {"type": "production_multiplier", "currency": "ore",
                           "factor": multiplier}}},
            "layers": {"L2": {
                "requires": [{"type": "milestone_achieved", "id": "ready"}],
                "cost": {"ore": layer_cost}}},
            "automations": {"auto": {
                "requires": [{"type": "layer_unlocked", "id": "L2"}],
                "cost": {"ore": "7"}, "target": "miner",
                "operation": "purchase_action", "interval": interval}},
        }
        if reset:
            structure["resets"] = {"rebirth": {
                "requires": [{"type": "layer_unlocked", "id": "L2"}],
                "reset_currencies": ["ore"], "reset_actions": ["miner"],
                "reset_layers": ["L2"], "reset_milestones": ["ready"],
                "reset_automations": ["auto"],
                "reward_currency": "core", "reward_amount": "1"}}
        return economy, build_structure(
            structure, currencies=list(economy.currencies),
            actions=list(economy.actions))

    def compare(self, model, structure, duration, step="1", schedule=None,
                **flags):
        kw = {"reset_schedule": schedule, **flags}
        slow = run_automation_lifecycle(
            model, structure, duration, step, **kw)
        fast = run_automation_lifecycle(
            model, structure, duration, step, accelerated=True, **kw)
        for field in ("events", "state", "unlocked_automations",
                      "trigger_attempts", "executed_actions", "reset_counts",
                      "scheduled_reset_count"):
            self.assertEqual(fast[field], slow[field], field)
        self.assertEqual(slow["tick_evaluations"],
                         slow["theoretical_fixed_tick_evaluations"])
        self.assertLessEqual(fast["tick_evaluations"], slow["tick_evaluations"])
        self.assertEqual(fast["fixed_ticks_avoided"],
                         slow["tick_evaluations"] - fast["tick_evaluations"])
        return fast

    def test_repeated_prestige_and_automation_reactivation(self):
        economy, structure = self.models()
        result = self.compare(
            economy, structure, "260",
            schedule=[{"time": "100", "id": "rebirth"},
                      {"time": "200", "id": "rebirth"}])
        self.assertGreater(result["fixed_ticks_avoided"], 0)
        self.assertEqual(result["reset_counts"]["rebirth"], 2)
        self.assertEqual(result["state"]["balances"]["core"], Decimal(2))
        self.assertEqual([event["time"] for event in result["events"]
                          if event["type"] == "scheduled_reset"],
                         [Decimal(100), Decimal(200)])

    def test_cost_and_effect_boundary_parameter_matrix(self):
        for cost in ("1", "5", "13", "31"):
            for interval in ("2", "5", "11"):
                for factor in ("1", "2", "3"):
                    with self.subTest(cost=cost, interval=interval, factor=factor):
                        economy, structure = self.models(
                            interval=interval, layer_cost=cost,
                            multiplier=factor, reset=False)
                        result = self.compare(economy, structure, "90")
                        self.assertEqual(result["evaluation_mode"],
                                         "conservative_event_jump_synthetic")

    def test_disabled_automation_and_unaffordable_layer(self):
        economy, structure = self.models(
            layer_cost="1000000", reset=False)
        result = self.compare(
            economy, structure, "1000", auto_purchase=False)
        self.assertGreater(result["fixed_ticks_avoided"], 500)
        self.assertEqual(result["executed_actions"], {})
        self.assertEqual(result["state"]["layers"], set())

    def test_multiple_automations_with_independent_due_clocks(self):
        economy, structure = self.models(interval="9", reset=False)
        structure["automations"]["other"] = {
            "requires": [{"type": "layer_unlocked", "id": "L2"}],
            "cost": {"ore": "3"}, "target": "miner",
            "operation": "purchase_action", "interval": "7",
        }
        result = self.compare(economy, structure, "160")
        self.assertGreater(result["accelerated_jumps"], 0)

    def test_long_horizon_can_skip_millions_without_buying(self):
        model = build_model({"currencies": {"ore": {"rate": "1"}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        output = run_automation_lifecycle(
            model, structure, "2419200", "0.05",
            accelerated=True, max_ticks=50000000)
        self.assertEqual(output["state"]["balances"]["ore"], Decimal("2419200"))
        self.assertLessEqual(output["tick_evaluations"], 2)
        self.assertGreater(output["fixed_ticks_avoided"], 48000000)
        self.assertEqual(output["events"], [])
        self.assertFalse(output["source_game_parity_verified"])

    def test_invalid_resource_budget_still_fails_closed(self):
        model = build_model({"currencies": {"ore": {"rate": 1}}})
        structure = build_structure({}, currencies=["ore"], actions=[])
        # Acceleration can now bypass a theoretical dense tick count when
        # event-jump safety proves that no intervening event is skipped.
        allowed = run_automation_lifecycle(
            model, structure, "1000000", "1",
            accelerated=True, max_ticks=999999, max_evaluations=10)
        self.assertEqual(allowed["state"]["balances"]["ore"], Decimal("1000000"))
        with self.assertRaises(ValueError):
            run_automation_lifecycle(
                model, structure, "100", "1",
                accelerated=True, max_ticks=100,
                max_evaluations=1)
        with self.assertRaises(ValueError):
            run_automation_lifecycle(
                model, structure, "1", "1", accelerated="yes")


if __name__ == "__main__":
    unittest.main()
