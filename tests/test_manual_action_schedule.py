"""Manual input schedule, automatic buying, reset and event-jump parity."""
import unittest
from decimal import Decimal

from balance.model import build_model
from balance.structural_lifecycle import build_structure
from balance.automation_lifecycle_runtime import run_automation_lifecycle
from balance.structural_scenario_cli import evaluate_structural_scenario


def scenario():
    economy = {"currencies": {
        "ore": {"initial": "0", "rate": "2"},
        "core": {"initial": "0", "rate": "0"}},
        "actions": {"miner": {
            "cost": {"ore": "4"}, "max_level": 2, "production": {"ore": "1"}}}}
    structure = {
        "milestones": {"ready": {"requires": [
            {"type": "action_level_at_least", "id": "miner", "value": 1}],
            "effect": "flag_only"}},
        "layers": {"upper": {"requires": [
            {"type": "milestone_achieved", "id": "ready"}]}},
        "automations": {"auto": {"requires": [
            {"type": "layer_unlocked", "id": "upper"}],
            "cost": {"ore": "2"}, "target": "miner",
            "operation": "purchase_action", "interval": "3"}},
        "resets": {"rebirth": {"requires": [
            {"type": "layer_unlocked", "id": "upper"}],
            "reset_currencies": ["ore"], "reset_actions": ["miner"],
            "reset_milestones": ["ready"], "reset_layers": ["upper"],
            "reset_automations": ["auto"],
            "reward_currency": "core", "reward_amount": "1"}},
    }
    manual = [
        {"time": "0", "id": "miner"},
        {"time": "2", "id": "miner"},
        {"time": "2", "id": "miner"},
        {"time": "6", "id": "miner"},
        {"time": "10", "id": "miner"},
    ]
    resets = [{"time": "8", "id": "rebirth"}]
    return economy, structure, manual, resets


class ManualScheduledPolicyTests(unittest.TestCase):
    def execute_scenario(self, *, accelerated=False, manual=None):
        raw, structure_raw, default_manual, resets = scenario()
        economy = build_model(raw)
        structure = build_structure(
            structure_raw, currencies=list(economy.currencies),
            actions=list(economy.actions))
        return run_automation_lifecycle(
            economy, structure, "13", "1",
            manual_action_schedule=default_manual if manual is None else manual,
            reset_schedule=resets, accelerated=accelerated)

    def test_explicit_manual_attempts_precede_automations_and_resets(self):
        baseline = self.execute_scenario()
        fast = self.execute_scenario(accelerated=True)
        for key in ("state", "events", "manual_attempts", "manual_purchases",
                    "executed_actions", "trigger_attempts", "reset_counts"):
            self.assertEqual(baseline[key], fast[key], key)
        self.assertEqual(baseline["manual_attempts"], {"miner": 5})
        self.assertEqual(baseline["manual_purchases"], {"miner": 3})
        self.assertEqual(
            [e["time"] for e in baseline["events"] if e["type"] == "manual_action_purchase"],
            [Decimal(2), Decimal(6), Decimal(10)])
        self.assertEqual(
            [e["time"] for e in baseline["events"] if e["type"] == "manual_action_blocked"],
            [Decimal(0), Decimal(2)])
        self.assertEqual(
            [e["time"] for e in baseline["events"] if e["type"] == "milestone"],
            [Decimal(2), Decimal(10)])
        self.assertEqual(baseline["reset_counts"]["rebirth"], 1)
        self.assertEqual(baseline["state"]["balances"]["core"], Decimal(1))
        self.assertGreater(fast["fixed_ticks_avoided"], 0)

    def test_two_clicks_same_tick_preserve_order_and_budget(self):
        raw, struct, _, resets = scenario()
        result = evaluate_structural_scenario({
            "economy": raw, "structure": struct, "duration": "13",
            "step": "1", "reset_schedule": resets,
            "manual_action_schedule": [
                {"time": "2", "id": "miner"},
                {"time": "2", "id": "miner"}],
            "accelerated": True,
        })
        self.assertEqual(result["manual_action_attempts"]["miner"], 2)
        self.assertEqual(result["manual_action_purchases"]["miner"], 1)
        self.assertEqual(result["first_event_times_by_type"]["milestone"]["ready"],
                         Decimal(2))
        self.assertFalse(result["source_game_parity_verified"])

    def test_explicit_no_manual_does_not_infer_human_play(self):
        raw, structure, _, resets = scenario()
        economy = build_model(raw)
        model = build_structure(
            structure, currencies=list(economy.currencies),
            actions=list(economy.actions))
        with self.assertRaises(ValueError):
            run_automation_lifecycle(
                economy, model, "13", "1", reset_schedule=resets,
                manual_action_schedule=[])
        # Above schedule fails because reset requires a layer previously
        # reached only through an explicitly purchased first producer.

    def test_invalid_manual_timestamps_and_id_fail_closed(self):
        invalid = (
            [{"time": "1.5", "id": "miner"}],
            [{"time": "14", "id": "miner"}],
            [{"time": "1", "id": "unknown"}],
            [{"time": "3", "id": "miner"}, {"time": "2", "id": "miner"}],
            [{"time": "2", "id": "miner", "unknown": 1}],
            [{"time": 0.5, "id": "miner"}],
            "not a list",
        )
        raw, structure_raw, _, reset = scenario()
        economy = build_model(raw)
        structure = build_structure(
            structure_raw, currencies=list(economy.currencies),
            actions=list(economy.actions))
        for manual in invalid:
            with self.subTest(manual=manual), self.assertRaises(ValueError):
                run_automation_lifecycle(
                    economy, structure, "13", "1",
                    reset_schedule=reset, manual_action_schedule=manual,
                    accelerated=True)


if __name__ == "__main__":
    unittest.main()
