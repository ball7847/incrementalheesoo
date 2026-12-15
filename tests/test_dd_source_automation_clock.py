import json
from pathlib import Path
import unittest
from balance.source_automation_archetypes import load_automation_archetypes

ROOT = Path(__file__).resolve().parents[1]


class DdSourceAutomationClockTests(unittest.TestCase):
    def test_catalog_classifies_callback_not_fake_game_seconds(self):
        row = next(x for x in load_automation_archetypes()["patterns"] if x["game_id"] == "dd")
        self.assertEqual(row["clock"], "interval_callback_nominal_500ms_wall_delta")
        self.assertIn("updateLarge", row["trigger"])
        self.assertTrue(any("CONFLICT" in s for s in row["blocking_gaps"]))
        self.assertFalse(row["source_game_automation_ready"])
        self.assertFalse(row["original_parity_supported"])

    def test_conflicting_deployed_script_must_not_be_verified(self):
        fixture = json.loads((ROOT/"games/dd/automation-source-scheduler.json").read_text(encoding="utf-8"))
        evidence = json.loads((ROOT/"sources/deployment-evidence.json").read_text(encoding="utf-8"))
        by_path = {x["repository_path"]: x for x in evidence if x["game_id"] == "dd"}
        self.assertEqual(by_path["scripts/script.js"]["status"], fixture["source_status"])
        self.assertEqual(by_path["scripts/gold.js"]["status"], fixture["gold_source_status"])
        self.assertEqual(by_path["scripts/script.js"]["comparison_commit"], fixture["commit"])
        self.assertEqual(fixture["schedule"]["nominal_interval_ms"], 500)
        self.assertEqual(fixture["schedule"]["callback_buy_max_once"], True)
        self.assertFalse(fixture["source_deployment_parity_verified"])
