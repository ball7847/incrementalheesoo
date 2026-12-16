import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from balance.full_horizon_parity_audit import audit_full_horizon_parity

PATH=Path(__file__).resolve().parents[1]/"balance/examples/full-horizon-weeklong-parity.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class FullHorizonParityTests(unittest.TestCase):
    def test_entire_week_604800_synthetic_game_seconds_exact(self):
        raw=fixture()
        original=copy.deepcopy(raw)
        report=audit_full_horizon_parity(raw)
        self.assertEqual(raw,original)
        self.assertTrue(report["entire_horizon_parity"])
        self.assertTrue(report["full_horizon_checked"])
        self.assertTrue(report["final_currency_conservation"])
        self.assertTrue(report["audit_valid"])
        self.assertEqual(report["verified_horizon_fraction"], 1)
        self.assertFalse(report["independent_original_game_validation"])
        self.assertIn("post_reset_credited_rate_recovery",
                      report["derived_interval_metrics_not_compared"])
        self.assertTrue(report["accelerated_is_faster_in_evaluations"])
        self.assertGreater(report["evaluation_reduction_fraction"], 0)
        self.assertEqual(report["theoretical_fixed_tick_evaluations"],60481)
        self.assertEqual(report["reset_transition_count"],7)
        self.assertGreater(report["hybrid_fixed_ticks_avoided"],50000)
        self.assertLess(report["hybrid_evaluations"],report["fixed_evaluations"])
        self.assertFalse(report["original_game_parity_verified"])
        self.assertIsNone(report["first_different_event_index"])

    def test_budget_and_invalid_contract_rejected(self):
        raw=fixture()
        raw["scenario"]["duration"]="9999990"
        with self.assertRaisesRegex(ValueError,"budget"):
            audit_full_horizon_parity(raw)
        for x in ([],{},{"scenario":{},"time_axis":"wall_seconds"}):
            with self.assertRaises(ValueError):
                audit_full_horizon_parity(x)

    def test_event_difference_is_reported_without_false_success(self):
        raw=fixture()
        raw["scenario"]["duration"]="20"
        raw["scenario"]["reset_schedule"]=[]
        from balance.full_horizon_parity_audit import evaluate_structural_scenario
        original=evaluate_structural_scenario
        def mutated(value):
            r=original(value)
            if value["accelerated"]:
                r["currency_ledger"]=copy.deepcopy(r["currency_ledger"])
                r["currency_ledger"]["ore"]["produced"]+=1
            return r
        with patch("balance.full_horizon_parity_audit.evaluate_structural_scenario",
                   side_effect=mutated):
            report=audit_full_horizon_parity(raw)
        self.assertFalse(report["entire_horizon_parity"])
        self.assertFalse(report["audit_valid"])
        self.assertIn("currency_ledger",report["differing_fields"])

if __name__=="__main__":
    unittest.main()
