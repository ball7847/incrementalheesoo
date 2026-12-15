import copy
import json
from pathlib import Path
import unittest
from balance.added_action_usage_audit import audit_added_action_usage
from balance.structural_design_portfolio import evaluate_design_portfolio

P=Path(__file__).resolve().parents[1]/"balance/examples/added-action-usage-audit.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class AddedActionUsageAuditTests(unittest.TestCase):
    def test_action_purchase_detected_from_manual_and_auto_policies(self):
        spec=fixture();before=copy.deepcopy(spec)
        audit=audit_added_action_usage(spec)
        self.assertEqual(spec,before)
        row=audit["candidate_results"][0]
        self.assertTrue(row["new_action_purchase_coverage"])
        self.assertTrue(row["goal_and_action_coverage_qualified"])
        evidence=row["added_actions"][0]["policies"]
        self.assertEqual(evidence[0]["manual_purchases"],1)
        self.assertEqual(evidence[1]["auto_purchased_levels"],1)
        self.assertFalse(audit["original_game_parity_verified"])

    def test_second_unpurchased_action_fails_only_action_coverage(self):
        spec=fixture()
        spec["portfolio"]["candidates"][0]["changes"].append({
            "group":"actions","id":"unused_action",
            "definition":{"cost":{"ore":"1000"},"max_level":1}})
        audit=audit_added_action_usage(spec)
        row=audit["candidate_results"][0]
        self.assertTrue(row["original_goal_qualified"])
        self.assertFalse(row["new_action_purchase_coverage"])
        self.assertEqual(row["added_actions"][-1]["policies"][0]["status"],
                         "no_purchase_observed_by_horizon")
        self.assertEqual(audit["actions_coverage_qualified_ids"],[])

    def test_ineligible_baseline_not_credited_with_actions(self):
        report=evaluate_design_portfolio(fixture()["portfolio"])
        p=report["baseline"]["policies"]["manual"]
        self.assertEqual(p["status"],"ineligible_missing_scheduled_content")
        self.assertIsNone(p["manual_purchases_by_action"])
        self.assertIsNone(p["automatic_purchased_levels_by_automation"])

    def test_strict_contract(self):
        for data in ({},[],{"portfolio":{},"source_verified":True}):
            with self.assertRaises(ValueError):
                audit_added_action_usage(data)
