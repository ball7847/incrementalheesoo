import json
from pathlib import Path
import tempfile
import unittest

from balance.manual_automation_policy_compare import compare_manual_and_automation, main


def fixture():
    return {
        "economy": {
            "currencies": {"ore": {"rate": "2"}},
            "actions": {"miner": {"cost": {"ore": "4"}, "max_level": 2,
                                  "production": {"ore": "1"}}},
        },
        "structure": {
            "automations": {"auto": {
                "requires": [{"type": "currency_at_least", "id": "ore", "value": 4}],
                "cost": {"ore": "1"},
                "operation": "purchase_action", "target": "miner",
                "interval": "2"}},
        },
        "duration": "10", "step": "1",
        "manual_action_schedule": [
            {"time": "2", "id": "miner"},
            {"time": "6", "id": "miner"},
        ],
    }


class ExplicitManualAutoCompareTests(unittest.TestCase):
    def test_four_policies_are_not_equivalent_and_observe_manual_inputs(self):
        report = compare_manual_and_automation(fixture())
        rows = report["scenarios"]
        self.assertEqual(set(rows), {
            "passive", "manual_only", "automation_only", "manual_and_automation"})
        self.assertTrue(all(x["status"] == "executed" for x in rows.values()))
        self.assertEqual(rows["passive"]["manual_attempts"], 0)
        self.assertEqual(rows["passive"]["automatic_purchases"], 0)
        self.assertEqual(rows["manual_only"]["manual_attempts"], 2)
        self.assertEqual(rows["manual_only"]["manual_purchases"], 2)
        self.assertEqual(rows["manual_only"]["automatic_purchases"], 0)
        self.assertEqual(rows["automation_only"]["manual_attempts"], 0)
        self.assertGreater(rows["automation_only"]["automatic_purchases"], 0)
        self.assertEqual(rows["manual_and_automation"]["manual_attempts"], 2)
        self.assertEqual(rows["manual_and_automation"]["manual_purchases"], 2)
        self.assertIsNone(report["observed_manual_input_seconds"])
        self.assertIsNone(report["human_clicks_saved"])
        self.assertFalse(report["original_game_parity_verified"])
        self.assertIn("automation_only_minus_manual_only", report["relative_to_manual_only"])

    def test_ineligible_prestige_is_explicit_not_silent(self):
        spec = fixture()
        spec["structure"]["milestones"] = {"m": {
            "requires": [{"type": "action_level_at_least", "id": "miner", "value": 1}],
            "effect": "flag_only"}}
        spec["structure"]["layers"] = {"L": {
            "requires": [{"type": "milestone_achieved", "id": "m"}]}}
        spec["structure"]["resets"] = {"r": {
            "requires": [{"type": "layer_unlocked", "id": "L"}],
            "reset_currencies": ["ore"], "reset_actions": ["miner"],
            "reward_currency": "core", "reward_amount": "1"}}
        spec["economy"]["currencies"]["core"] = {"rate": "0"}
        spec["reset_schedule"] = [{"time": "3", "id": "r"}]
        report = compare_manual_and_automation(spec)
        self.assertEqual(report["scenarios"]["passive"]["status"],
                         "ineligible_scheduled_prestige")
        self.assertIsNone(report["scenarios"]["passive"]["final_balances"])
        self.assertEqual(report["scenarios"]["manual_only"]["status"], "executed")
        self.assertIsNone(report["relative_to_manual_only"]["passive_minus_manual_only"])

    def test_cli_output_is_valid_json_and_nonfabricated(self):
        with tempfile.TemporaryDirectory() as d:
            source, output = Path(d) / "in.json", Path(d) / "out.json"
            source.write_text(json.dumps(fixture()), encoding="utf-8")
            main([str(source), "--output", str(output)])
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["scenarios"]["manual_only"]["manual_attempts"], 2)
            self.assertIsNone(report["human_clicks_saved"])

    def test_reject_unknown_rules(self):
        spec = fixture()
        spec["unsupported"] = "infer_actual_user_play"
        with self.assertRaises(ValueError):
            compare_manual_and_automation(spec)


if __name__ == "__main__":
    unittest.main()
