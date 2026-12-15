import copy
import json
from pathlib import Path
import unittest

from balance.structural_content_coverage import audit_added_content_coverage
from balance.content_covered_design_export import export_content_covered_design
from balance.structural_design_package_audit import audit_exported_structure

PATH=Path(__file__).resolve().parents[1]/"balance/examples/structural-content-coverage.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class ContentCoveredDesignExportTests(unittest.TestCase):
    def test_selected_new_automation_is_used_and_exported(self):
        raw=fixture()
        old=copy.deepcopy(raw)
        result=export_content_covered_design(raw)
        self.assertEqual(raw,old)
        self.assertEqual(result["status"],"qualified_observed_new_content_design_package")
        self.assertEqual(result["selected_id"],"mixed")
        package=result["package"]
        self.assertEqual(package["schema"],"synthetic_growth_structure_design_v1")
        self.assertFalse(package["new_content_user_approved"])
        self.assertFalse(package["automatically_applied"])
        self.assertIn("auto_miner",package["scenario"]["structure"]["automations"])
        replay=audit_exported_structure({
            "status":"qualified_synthetic_design_export", "package":package,
            "user_approved":False, "applied":False})
        self.assertTrue(replay["matched"])

    def test_unused_added_automation_blocks_export_even_if_goals_pass(self):
        raw=fixture()
        mixed=next(x for x in raw["portfolio"]["candidates"] if x["id"]=="mixed")
        mixed["changes"].append({
            "group":"automations","id":"never_exercised",
            "definition":{"requires":[{"type":"currency_at_least",
                                       "id":"ore","value":"1000"}],
                          "acquisition":"free_unlock","operation":"purchase_action",
                          "target":"miner","interval":"1"}
        })
        coverage=audit_added_content_coverage(raw)
        self.assertIsNone(coverage["coverage_recommended_id"])
        result=export_content_covered_design(raw)
        self.assertIsNone(result["package"])
        self.assertEqual(result["status"],"no_qualified_new_content_export")
        self.assertFalse(result["automatically_applied"])

    def test_bad_contract_rejected(self):
        for payload in ({},[],{"portfolio":{},"override_source_parity":True}):
            with self.assertRaises(ValueError):
                export_content_covered_design(payload)
