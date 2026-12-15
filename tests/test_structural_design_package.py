from copy import deepcopy
import json
from pathlib import Path
import unittest
from balance.structural_design_package import export_structural_design

PATH=Path(__file__).resolve().parents[1]/"balance/examples/structural-design-package.json"
def spec():return json.loads(PATH.read_text(encoding="utf-8"))

class StructuralDesignPackageTests(unittest.TestCase):
    def test_qualified_four_layer_proposal_is_exportable_without_approval(self):
        data=spec()
        before=deepcopy(data)
        result=export_structural_design(data)
        self.assertEqual(data,before)
        self.assertEqual(result["status"],"qualified_synthetic_design_export")
        self.assertEqual(result["selected_id"],"speed_factor_half")
        package=result["package"]
        self.assertEqual(package["schema"],"synthetic_growth_structure_design_v1")
        self.assertEqual(len(package["scenario"]["structure"]["layers"]),4)
        self.assertEqual(len(package["goal_observations"]),8)
        self.assertTrue(all(x["qualified"] for x in package["goal_observations"]))
        self.assertIsNone(package["source_game_provenance"])
        self.assertFalse(package["new_content_user_approved"])
        self.assertFalse(package["automatically_applied"])

    def test_unqualified_explicit_baseline_cannot_export(self):
        data=spec()
        data["selected_id"]="baseline"
        report=export_structural_design(data)
        self.assertEqual(report["status"],"no_qualified_design_export")
        self.assertIsNone(report["package"])

    def test_invalid_candidate_rejected_instead_of_fallback(self):
        data=spec()
        data["selected_id"]="does-not-exist"
        with self.assertRaises(ValueError):
            export_structural_design(data)

    def test_empty_qualification_is_not_exported(self):
        data=spec()
        data["portfolio"]["goals"][0]["target"]="1234567"
        report=export_structural_design(data)
        self.assertIsNone(report["package"])
        self.assertFalse(report["applied"])
