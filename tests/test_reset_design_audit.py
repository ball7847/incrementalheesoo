import copy
import json
from pathlib import Path
import unittest

from balance.reset_design_audit import audit_reset_design

PATH=Path(__file__).resolve().parents[1]/"balance/examples/reset-design-audit.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class ResetDesignAuditTests(unittest.TestCase):
    def test_wiping_reset_and_no_wipe_policies(self):
        spec=fixture()
        original=copy.deepcopy(spec)
        report=audit_reset_design(spec)
        self.assertEqual(spec,original)
        rows={r["candidate_id"]:r["policies"][0] for r in report["candidate_results"]}
        self.assertEqual(rows["ore_wipe"]["transition_count"],2)
        self.assertEqual(rows["ore_wipe"]["scheduled_count"],2)
        self.assertEqual(rows["ore_wipe"]["automatic_count"],0)
        self.assertGreater(rows["ore_wipe"]["cleared_count"],0)
        self.assertEqual(rows["no_wipe"]["cleared_count"],0)
        self.assertEqual(str(rows["ore_wipe"]["reward_by_currency"]["core"]),"2")
        self.assertTrue(rows["ore_wipe"]["all_currency_balances_reconciled"])
        self.assertEqual(len(rows["ore_wipe"]["credited_rate_recovery"]),
                         rows["ore_wipe"]["transition_count"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_fast_and_fixed_produce_same_transition_observations(self):
        spec=fixture()
        first=audit_reset_design(spec)
        spec["portfolio"]["accelerated"]=False
        second=audit_reset_design(spec)
        for row1,row2 in zip(first["candidate_results"],second["candidate_results"]):
            self.assertEqual(row1["policies"][0]["transitions"],
                             row2["policies"][0]["transitions"])

    def test_ineligible_policy_has_null_not_zero(self):
        spec=fixture()
        spec["portfolio"]["candidates"].append({"id":"missing_reset",
            "changes":[{"group":"currencies","id":"other",
                        "definition":{"initial":"0","rate":"0"}}]})
        report=audit_reset_design(spec)
        row=next(x["policies"][0] for x in report["candidate_results"]
                 if x["candidate_id"]=="missing_reset")
        self.assertNotEqual(row["status"],"executed")
        self.assertIsNone(row["transition_count"])
        self.assertIsNone(row["transitions"])

    def test_rejects_unsupported_envelope(self):
        for bad in ({},[],{"portfolio":{},"sourced_original":True}):
            with self.assertRaises(ValueError):
                audit_reset_design(bad)

if __name__=="__main__":
    unittest.main()
