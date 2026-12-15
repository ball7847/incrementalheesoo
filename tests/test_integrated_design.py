"""Integrated source-independent economy design pipeline regression."""
import json
import unittest
from copy import deepcopy
from pathlib import Path

from balance.integrated_design import integrated_design_report

ROOT = Path(__file__).resolve().parents[1]


class IntegratedDesignTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(
            (ROOT / "balance/examples/five-cycle-economy.json").read_text())
        self.spec = json.loads(
            (ROOT / "balance/examples/integrated-five-cycle-design.json").read_text())

    def test_qualified_design_reports_five_cycle_audit(self):
        result = integrated_design_report(self.config, self.spec, verify_half_step=True)
        self.assertEqual(result["status"], "qualified_candidate_audited")
        self.assertGreater(result["candidate_search"]["qualified_candidate_count"], 0)
        self.assertIsNotNone(result["selected_economy_parameters"])
        self.assertEqual(result["cycle_audit"]["requested_reset_count"], 5)
        self.assertEqual(len(result["cycle_audit"]["policies"]), 2)
        self.assertFalse(result["original_runtime_verified"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_impossible_targets_do_not_audit_or_export(self):
        self.spec["goals"] = {
            "prestige:ascend#1": "1", "prestige:ascend#2": "2"}
        self.spec["relative_tolerance"] = "0"
        result = integrated_design_report(self.config, self.spec)
        self.assertEqual(result["status"], "no_qualified_candidate")
        self.assertIsNone(result["selected_economy_parameters"])
        self.assertIsNone(result["cycle_audit"])
        self.assertEqual(result["candidate_search"]["qualified_candidate_count"], 0)

    def test_reject_bad_audit_even_when_no_candidate_qualifies(self):
        self.spec["goals"] = {"prestige:ascend#1": "1"}
        self.spec["cycle_audit"]["fast_ratio"] = "1"
        with self.assertRaises(ValueError):
            integrated_design_report(self.config, self.spec)

    def test_reject_wrong_prestige_and_currency(self):
        self.spec["cycle_audit"]["prestige"] = "unregistered"
        with self.assertRaises(ValueError):
            integrated_design_report(self.config, self.spec)
        self.spec["cycle_audit"]["prestige"] = "ascend"
        self.spec["cycle_audit"]["currency"] = "missing"
        with self.assertRaises(ValueError):
            integrated_design_report(self.config, self.spec)

    def test_reserve_limits_total_computational_work(self):
        with self.assertRaises(ValueError):
            integrated_design_report(self.config, self.spec, max_total_ticks=100)

    def test_no_mutation_of_economy_or_spec(self):
        before_config = deepcopy(self.config)
        before_spec = deepcopy(self.spec)
        integrated_design_report(self.config, self.spec)
        self.assertEqual(self.config, before_config)
        self.assertEqual(self.spec, before_spec)


if __name__ == "__main__":
    unittest.main()
