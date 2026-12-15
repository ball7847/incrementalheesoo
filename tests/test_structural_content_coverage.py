import copy
import json
from pathlib import Path
import unittest

from balance.structural_design_portfolio import evaluate_design_portfolio
from balance.structural_content_coverage import audit_added_content_coverage

P = Path(__file__).resolve().parents[1]/"balance/examples/structural-content-coverage.json"

def fixture():
    return json.loads(P.read_text(encoding="utf-8"))


class AddedStructuralContentCoverageTests(unittest.TestCase):
    def test_observed_new_auto_is_counted_only_when_executed(self):
        raw = fixture()
        previous = copy.deepcopy(raw)
        report = audit_added_content_coverage(raw)
        self.assertEqual(raw, previous)
        self.assertEqual(report["coverage_recommended_id"], "mixed")
        candidate = next(x for x in report["candidate_coverage"] if x["candidate_id"]=="mixed")
        proof = candidate["added_structural_objects"][0]
        self.assertEqual(proof["id"], "auto_miner")
        self.assertIn("automatic_action", proof["required_evidence"])
        self.assertTrue(proof["observed_in_any_policy"])
        self.assertTrue(candidate["goal_and_added_content_qualified"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_unobserved_added_auto_does_not_inherit_other_goals_success(self):
        raw = fixture()
        mixed = next(x for x in raw["portfolio"]["candidates"] if x["id"]=="mixed")
        mixed["changes"].append({
            "group": "automations", "id": "unused_auto",
            "definition": {"requires": [{
                "type": "currency_at_least", "id": "ore", "value": "1000"}],
                "acquisition": "free_unlock",
                "operation": "purchase_action", "target": "miner",
                "interval": "1"}
        })
        report = audit_added_content_coverage(raw)
        row = next(x for x in report["candidate_coverage"] if x["candidate_id"]=="mixed")
        self.assertTrue(row["original_goal_qualified"])
        self.assertFalse(row["added_content_coverage_qualified"])
        self.assertIsNone(report["coverage_recommended_id"])
        unused = next(x for x in row["added_structural_objects"] if x["id"]=="unused_auto")
        self.assertFalse(unused["observed_in_any_policy"])
        self.assertTrue(all(x["status"]=="not_observed_by_horizon" for x in unused["policies"]))
        self.assertFalse(row["economic_changes_usage_audited"])

    def test_original_portfolio_receives_actual_event_ledger(self):
        raw = fixture()["portfolio"]
        result = evaluate_design_portfolio(raw)
        self.assertIsNone(result["baseline"]["policies"]["auto"]["observed_structural_events"] if
                          result["baseline"]["policies"]["auto"]["status"]!="executed" else None)
        by = next(x for x in result["candidate_results"] if x["id"]=="mixed")
        self.assertIn("auto_miner", by["policies"]["auto"]["observed_structural_events"]["automatic_action"])
        self.assertEqual(result["recommended_id"], "mixed")

    def test_invalid_contract_rejected(self):
        for raw in ({}, [], {"portfolio":{}, "claim_original_parity":True}):
            with self.assertRaises(ValueError):
                audit_added_content_coverage(raw)
