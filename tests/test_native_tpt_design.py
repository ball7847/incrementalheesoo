"""Original TPT browser evidence gate before hypothetical, policy-specific design."""
import json
import unittest
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from balance.native_tpt_design import tpt_original_scoped_design

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "balance/examples/tpt-native-policy-specific-design.json"


class OriginalTPTDesignTests(unittest.TestCase):
    def setUp(self):
        self.specification = json.loads(SPEC.read_text())

    def design(self, **kwargs):
        return tpt_original_scoped_design(self.specification, **kwargs)

    def test_native_original_ui_gate_all_three_policies(self):
        result = self.design()
        gate = result["original_policy_gate"]
        self.assertEqual(set(gate), {"buy-now", "buy-at2", "no-p11"})
        self.assertEqual(gate["buy-now"]["within_tolerance_count"], 4)
        self.assertEqual(gate["buy-at2"]["within_tolerance_count"], 4)
        self.assertEqual(gate["no-p11"]["within_tolerance_count"], 1)
        self.assertTrue(all(item["external_source_sha_verified"] for item in gate.values()))
        self.assertEqual(gate["no-p11"]["censor_conflict_count"], 0)
        self.assertFalse(result["original_source_overall_parity_proven"])

    def test_find_concrete_change_meeting_different_policy_goals(self):
        result = self.design(verify_half_step=True)
        self.assertEqual(result["status"], "qualified_hypothetical_design")
        self.assertEqual(result["candidate_count"], 6)
        self.assertGreater(result["qualified_candidate_count"], 0)
        chosen = result["selected_proposal"]
        self.assertTrue(chosen["qualified"])
        self.assertEqual(chosen["values"]["/prestiges/p/threshold"], Decimal("8"))
        self.assertEqual(chosen["values"]["/actions/p11/production/points"], Decimal("1"))
        self.assertEqual(chosen["policy_times"]["buy-now"]["second_p"], Decimal("8.05"))
        self.assertEqual(chosen["policy_times"]["buy-at2"]["second_p"], Decimal("10.05"))
        self.assertIsNone(chosen["policy_times"]["no-p11"]["second_p"])
        self.assertFalse(result["original_runtime_verified_for_modified_candidate"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_no_candidate_does_not_make_up_recommendation(self):
        self.specification["policy_goal_times"]["buy-now"]["prestige:p#2"] = "1"
        self.specification["policy_goal_times"]["buy-at2"]["prestige:p#2"] = "2"
        self.specification["absolute_tolerance_seconds"] = "0"
        result = self.design()
        self.assertEqual(result["status"], "no_qualified_hypothetical_design")
        self.assertIsNone(result["selected_proposal"])

    def test_fail_closed_on_original_event_disagreement(self):
        from balance import native_tpt_design as module
        real = module.compare_observations

        def mismatch(config, reference, *, evidence_root):
            result = real(config, reference, evidence_root=evidence_root)
            if reference["scenario"]["policy_id"] == "tpt-original-ui-buy-now":
                result = dict(result)
                result["time_mismatch_count"] = 1
            return result

        with patch.object(module, "compare_observations", side_effect=mismatch):
            result = self.design()
        self.assertEqual(result["status"], "blocked_original_ui_baseline_mismatch")
        self.assertIsNone(result["selected_proposal"])
        self.assertEqual(result["candidate_count"], 0)

    def test_reject_other_game_mechanics_and_large_grid(self):
        self.specification["variations"]["/currencies/points/rate"] = ["0", "1", 2]
        with self.assertRaisesRegex(ValueError, "original P threshold"):
            self.design()
        self.specification = json.loads(SPEC.read_text())
        self.specification["variations"]["/prestiges/p/threshold"] = ["1", "10", 25]
        with self.assertRaisesRegex(ValueError, "budget"):
            self.design()

    def test_reject_unobserved_policies_and_invalid_time(self):
        self.specification["policy_goal_times"]["no-p11"] = {"prestige:p#2": "20"}
        with self.assertRaises(ValueError):
            self.design()
        self.specification = json.loads(SPEC.read_text())
        self.specification["absolute_tolerance_seconds"] = "-1"
        with self.assertRaises(ValueError):
            self.design()

    def test_tick_budget_and_no_mutation(self):
        before = deepcopy(self.specification)
        with self.assertRaises(ValueError):
            self.design(max_total_ticks=10)
        self.design()
        self.assertEqual(self.specification, before)


if __name__ == "__main__":
    unittest.main()
