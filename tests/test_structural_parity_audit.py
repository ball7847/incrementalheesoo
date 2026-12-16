import copy
import unittest
from decimal import Decimal
import json
from pathlib import Path
from balance.structural_parity_audit import audit_prefix_parity

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/structural-prefix-parity.json"

def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))

class StructuralPrefixParityTests(unittest.TestCase):
    def test_representative_prefixes_are_exact_synthetic(self):
        spec=fixture()
        before=copy.deepcopy(spec)
        result=audit_prefix_parity(spec)
        self.assertEqual(before,spec)
        self.assertTrue(result["all_prefixes_match"])
        self.assertTrue(result["full_horizon_checked"])
        self.assertEqual([p["prefix_game_seconds"] for p in result["prefixes"]],
                         [Decimal(10),Decimal(30),Decimal(60),Decimal(120)])
        self.assertFalse(result["original_game_parity_verified"])
        self.assertIn("post_reset_credited_rate_recovery",
                      result["derived_interval_metrics_not_compared"])

    def test_accounting_and_reset_transition_channels_are_checked(self):
        spec=fixture()
        report=audit_prefix_parity(spec)
        self.assertTrue(report["all_prefixes_match"])
        self.assertTrue(set(("currency_ledger","currency_conservation",
                             "reset_transition_audits","checkpoint_snapshots","automation_lifecycle_stages")).issubset(
                             __import__("balance.structural_parity_audit",
                                        fromlist=["COMPARE_FIELDS"]).COMPARE_FIELDS))

    def test_prefix_subset_not_full_horizon(self):
        spec=fixture()
        spec["prefix_times"]=["10","30"]
        report=audit_prefix_parity(spec)
        self.assertFalse(report["full_horizon_checked"])
        self.assertTrue(report["all_prefixes_match"])

    def test_budget_rejects_unsampled_long_fixed_run(self):
        spec=fixture()
        spec["scenario"]["duration"]="2419200"
        spec["prefix_times"]=["600","2419200"]
        with self.assertRaisesRegex(ValueError,"budget"):
            audit_prefix_parity(spec)

    def test_manual_future_schedule_trimmed(self):
        spec=fixture()
        spec["scenario"]["manual_action_schedule"].append({"time":"80","id":"miner"})
        spec["prefix_times"]=["10","30"]
        self.assertTrue(audit_prefix_parity(spec)["all_prefixes_match"])

    def test_bad_prefix_validation(self):
        for times in ([],["30","10"],["11.5"],["121"],["10","10"]):
            spec=fixture()
            spec["prefix_times"]=times
            with self.assertRaises(ValueError):
                audit_prefix_parity(spec)

if __name__=="__main__":
    unittest.main()
