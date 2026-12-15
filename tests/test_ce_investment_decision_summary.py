"""CE-derived purchase metrics must not manufacture original native payback."""
import importlib.util
from decimal import Decimal
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "ce_investment_decision_summary",
    ROOT / "growth-models/ce_investment_decision_summary.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CEInvestmentDecisionTests(unittest.TestCase):
    def test_source_scoped_five_policies(self):
        result = MODULE.analyze()
        self.assertEqual(result["policy_count"], 5)
        rows = {row["policy"]: row for row in result["rows"]}
        self.assertEqual(rows["cpu-first"]["final_money_delta_vs_no_buy"], Decimal("0.1813234"))
        self.assertEqual(rows["base-only"]["final_money_delta_vs_no_buy"], Decimal("-0.0300000"))
        self.assertEqual(rows["cpu-only"]["final_rate_delta_vs_no_buy"], Decimal("0.0021"))
        self.assertEqual(len(rows["cpu-first"]["partial_source_vm_purchases"]), 2)
        self.assertEqual(rows["cpu-first"]["partial_source_vm_purchases"][0]["source_vm_spent"], Decimal("0.0200000"))
        self.assertEqual(rows["cpu-first"]["partial_source_vm_purchases"][1]["source_vm_spent"], Decimal("0.0300000"))
        self.assertFalse(result["per_purchase_payback_time_known"])
        self.assertFalse(result["native_original_json_sha_verified_here"])
        self.assertFalse(result["automatic_balance_ready"])


if __name__ == "__main__":
    unittest.main()
