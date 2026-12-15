from copy import deepcopy
import json
from pathlib import Path
import unittest
from balance.automation_content_prototypes import propose_automation_design

PATH=Path(__file__).resolve().parents[1]/"balance/examples/automation-content-prototypes.json"

def fixture():return json.loads(PATH.read_text(encoding="utf-8"))

class AutomationContentPrototypesTests(unittest.TestCase):
    def test_explicit_choices_generate_new_automation_candidates(self):
        spec=fixture()
        before=deepcopy(spec)
        report=propose_automation_design(spec)
        self.assertEqual(spec,before)
        self.assertEqual(report["enumerated_count"],4)
        self.assertEqual(report["unique_candidate_count"],4)
        self.assertEqual(report["portfolio_result"]["recommended_id"],"auto-concept-001")
        self.assertEqual(report["recommended_definition"]["interval"],"1")
        self.assertEqual(report["recommended_definition"]["cost"],{"ore":"1"})
        self.assertFalse(report["new_content_user_approved"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_unchanged_automation_not_silently_overwritten(self):
        spec=fixture()
        spec["portfolio"]["scenario"]["structure"]["automations"]={"auto_miner":{}}
        with self.assertRaises(ValueError):
            propose_automation_design(spec)

    def test_combinatorial_budget_rejects_big_search(self):
        spec=fixture()
        spec["automation"]["batch_options"]=[1,2,3,4]
        with self.assertRaisesRegex(ValueError,"grid"):
            propose_automation_design(spec)

    def test_invalid_cost_and_free_acquisition(self):
        spec=fixture()
        spec["automation"]["cost_options"]=[{"other":"1"}]
        with self.assertRaises(ValueError):
            propose_automation_design(spec)
        spec=fixture()
        spec["automation"]["acquisition"]="free_unlock"
        with self.assertRaises(ValueError):
            propose_automation_design(spec)

    def test_duplicate_choices_collapse(self):
        spec=fixture()
        spec["automation"]["interval_options"]=["1","1"]
        result=propose_automation_design(spec)
        self.assertEqual(result["enumerated_count"],4)
        self.assertEqual(result["unique_candidate_count"],2)
