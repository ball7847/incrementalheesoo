import json
from pathlib import Path
import tempfile
import unittest
from decimal import Decimal

from balance.structural_scenario_cli import evaluate_structural_scenario, main


ROOT = Path(__file__).resolve().parents[1]


class StructuralScenarioCLITests(unittest.TestCase):
    def setUp(self):
        file = ROOT / "balance/examples/automation-layer-prestige-scenario.json"
        self.spec = json.loads(file.read_text(encoding="utf-8"))

    def test_full_scenario_records_pre_and_post_reset_automation(self):
        report = evaluate_structural_scenario(self.spec)
        first = report["first_event_times_by_type"]
        self.assertEqual(first["automation_activation"]["auto"], Decimal(2))
        self.assertEqual(first["scheduled_reset"]["rebirth"], Decimal(5))
        self.assertEqual(report["reset_counts"]["rebirth"], 1)
        self.assertEqual(report["final_state"]["balances"]["core"], Decimal(1))
        self.assertFalse(report["source_game_parity_verified"])
        self.assertFalse(report["real_time_or_manual_input_time_observed"])
        self.assertIn("automation_unlock", first)

    def test_json_cli_exports_serializable_events(self):
        source = ROOT / "balance/examples/automation-layer-prestige-scenario.json"
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report.json"
            main([str(source), "--output", str(output)])
            doc = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(doc["reset_counts"]["rebirth"], 1)
            self.assertEqual(doc["first_event_times_by_type"]["scheduled_reset"]["rebirth"], "5")
            self.assertEqual(doc["final_state"]["balances"]["core"], "1")

    def test_unsupported_rules_and_missing_schedule_fail_closed(self):
        bad = dict(self.spec)
        bad.pop("reset_schedule")
        with self.assertRaises(ValueError):
            evaluate_structural_scenario(bad)
        bad = dict(self.spec)
        bad["some_new_rule"] = 1
        with self.assertRaises(ValueError):
            evaluate_structural_scenario(bad)


if __name__ == "__main__":
    unittest.main()
