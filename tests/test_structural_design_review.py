import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from balance.structural_design_review import review_structural_design

PATH=Path(__file__).resolve().parents[1]/"balance/examples/structural-content-coverage.json"
def fixture():return json.loads(PATH.read_text(encoding="utf-8"))

class StructuralDesignReviewTests(unittest.TestCase):
    def test_qualified_used_design_passes_all_synthetic_gates(self):
        raw=fixture();old=copy.deepcopy(raw)
        result=review_structural_design(raw)
        self.assertEqual(raw,old)
        self.assertEqual(result["status"],"synthetic_design_reviewable")
        self.assertTrue(result["ready_for_user_review"])
        self.assertEqual(result["selected_id"],"mixed")
        self.assertTrue(result["replay_audit"]["matched"])
        self.assertEqual(result["dependency_audit"]["cycles"],[])
        self.assertEqual(result["package"]["schema"],"synthetic_growth_structure_design_v1")
        self.assertFalse(result["original_game_parity_verified"])
        self.assertFalse(result["applied"])

    def test_unused_automation_blocks_review(self):
        data=fixture()
        candidate=next(x for x in data["portfolio"]["candidates"] if x["id"]=="mixed")
        candidate["changes"].append({
            "group":"automations","id":"unused",
            "definition":{"requires":[{"type":"currency_at_least","id":"ore","value":"1000"}],
                          "operation":"purchase_action","target":"miner",
                          "acquisition":"free_unlock","interval":"1"}
        })
        result=review_structural_design(data)
        self.assertFalse(result["ready_for_user_review"])
        self.assertIsNone(result["package"])
        self.assertIsNone(result["replay_audit"])

    def test_new_currency_must_be_spent_after_inflow(self):
        source = PATH.parent / "added-currency-flow-audit.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        result = review_structural_design(data)
        self.assertTrue(result["ready_for_user_review"])
        self.assertEqual(result["selected_id"], "circulating")
        self.assertEqual(result["currency_flow_audit"]["currency_flow_qualified_ids"],
                         ["circulating"])

    def test_unused_new_currency_blocks_review(self):
        source = PATH.parent / "added-currency-flow-audit.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        data["portfolio"]["candidates"] = [data["portfolio"]["candidates"][1]]
        result = review_structural_design(data)
        self.assertFalse(result["ready_for_user_review"])
        self.assertIsNone(result["package"])

    def test_candidate_fallback_on_dependency_failure(self):
        data = fixture()
        best = next(x for x in data["portfolio"]["candidates"] if x["id"] == "mixed")
        second = copy.deepcopy(best)
        second["id"] = "z_fallback"
        data["portfolio"]["candidates"].append(second)
        from balance.structural_design_review import audit_structural_dependencies
        def first_bad_then_real(*args, **kwargs):
            if not hasattr(first_bad_then_real, "called"):
                first_bad_then_real.called = True
                return {"cycles": [["mock_static_cycle"]]}
            return audit_structural_dependencies(*args, **kwargs)
        with patch("balance.structural_design_review.audit_structural_dependencies",
                   side_effect=first_bad_then_real):
            report = review_structural_design(data)
        self.assertTrue(report["ready_for_user_review"])
        self.assertEqual(report["selected_id"], "z_fallback")
        self.assertEqual(report["rejected_higher_priority_candidates"][0]["candidate_id"],
                         "mixed")
        self.assertEqual(report["rejected_higher_priority_candidates"][0]["reason"],
                         "dependency_cycle")
        self.assertFalse(report["original_game_parity_verified"])

    def test_when_every_candidate_fails_integrity_gate_no_package(self):
        data = fixture()
        with patch("balance.structural_design_review.audit_exported_structure",
                   return_value={"matched": False}):
            report = review_structural_design(data)
        self.assertFalse(report["ready_for_user_review"])
        self.assertIsNone(report["package"])
        self.assertEqual(report["status"],
                         "synthetic_design_blocked_by_dependency_or_replay")
        self.assertTrue(report["rejected_higher_priority_candidates"])

    def test_contract_rejected(self):
        for raw in ({},[],{"portfolio":{},"claim_verified":True}):
            with self.assertRaises(ValueError):
                review_structural_design(raw)

    def test_new_unpurchased_action_blocks_review(self):
        data = fixture()
        for candidate in data["portfolio"]["candidates"]:
            candidate["changes"].append({
                "group": "actions", "id": "unused",
                "definition": {"cost": {"ore": "1000"}, "max_level": 1},
            })
        result = review_structural_design(data)
        self.assertFalse(result["ready_for_user_review"])
        self.assertIsNone(result["package"])
        self.assertEqual(result["action_usage_audit"]["actions_coverage_qualified_ids"], [])

    def test_purchased_new_action_allows_review(self):
        data = json.loads((PATH.parent / "added-action-usage-audit.json").read_text(encoding="utf-8"))
        result = review_structural_design(data)
        self.assertTrue(result["ready_for_user_review"])
        self.assertEqual(result["selected_id"], "new_economy")
        self.assertFalse(result["user_approved"])

    def test_fallback_to_other_candidate_when_best_has_unused_action(self):
        data = fixture()
        mixed = next(x for x in data["portfolio"]["candidates"] if x["id"] == "mixed")
        alternative = copy.deepcopy(mixed)
        alternative["id"] = "z_fallback"
        data["portfolio"]["candidates"].append(alternative)
        mixed["changes"].append({"group": "actions", "id": "unused",
                                 "definition": {"cost": {"ore": "1000"}, "max_level": 1}})
        result = review_structural_design(data)
        self.assertTrue(result["ready_for_user_review"])
        self.assertEqual(result["selected_id"], "z_fallback")
