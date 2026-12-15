import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_design_package import export_structural_design
from balance.structural_design_package_audit import audit_exported_structure

P=Path(__file__).resolve().parents[1]/"balance/examples/structural-design-package.json"

def package():
    return export_structural_design(json.loads(P.read_text(encoding="utf-8")))

class StructuralDesignPackageAuditTests(unittest.TestCase):
    def test_replay_qualified_four_layer_28virtual_day_package(self):
        original=package()
        untouched=copy.deepcopy(original)
        result=audit_exported_structure(original)
        self.assertEqual(original,untouched)
        self.assertTrue(result["matched"])
        self.assertEqual(result["policy_runs"][0]["reset_counts"],
                         {"rebirth":28,"ascend":4,"transcend":2})
        self.assertEqual(result["replayed_goal_error"],Decimal(0))
        self.assertFalse(result["user_approved"])
        self.assertFalse(result["original_game_parity_verified"])

    def test_tampered_goal_time_detected(self):
        data=package()
        data["package"]["goal_observations"][0]["observed"]=Decimal(123)
        result=audit_exported_structure(data)
        self.assertFalse(result["matched"])
        self.assertEqual(len(result["mismatched_goals"]),1)

    def test_approval_or_source_parity_forgery_is_rejected(self):
        for field,value in (("original_game_parity_verified",True),
                            ("new_content_user_approved",True),
                            ("source_game_provenance",{"game":"shark"})):
            data=package()
            data["package"][field]=value
            with self.assertRaises(ValueError):
                audit_exported_structure(data)

    def test_nonqualified_or_empty_package_is_rejected(self):
        for data in ({}, {"status":"no_qualified_design_export","package":None}):
            with self.assertRaises(ValueError):
                audit_exported_structure(data)
