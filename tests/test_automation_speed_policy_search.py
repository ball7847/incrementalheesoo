import copy
import json
from decimal import Decimal
from pathlib import Path
import unittest

from balance.automation_speed_policy_search import compare_speed_purchase_times


def fixture():
    path=Path(__file__).resolve().parents[1]/"balance/examples/automation-speed-policy-search.json"
    return json.loads(path.read_text(encoding="utf-8"))


class SpeedPolicySearchTests(unittest.TestCase):
    def test_early_speed_purchase_beats_later_candidates(self):
        raw=fixture()
        original=copy.deepcopy(raw)
        result=compare_speed_purchase_times(raw)
        self.assertEqual(raw,original)
        self.assertTrue(result["has_qualified_choice"])
        self.assertEqual(result["recommended_purchase_time"],Decimal(2))
        self.assertEqual([row["goal_observed"] for row in result["candidate_results"]],
                         [Decimal(8),Decimal(6),Decimal(8),Decimal(8)])
        self.assertFalse(result["original_game_parity_verified"])

    def test_fast_fixed_candidate_parity(self):
        raw=fixture()
        fast=compare_speed_purchase_times(raw)
        raw["scenario"]["accelerated"]=False
        slow=compare_speed_purchase_times(raw)
        for a,b in zip(fast["candidate_results"],slow["candidate_results"]):
            for key in ("goal_observed","terminal_balance","action_levels","automation_speed_levels"):
                self.assertEqual(a[key],b[key])

    def test_unreachable_goal_no_false_selection(self):
        raw=fixture()
        raw["goal"]["occurrence"]=100
        result=compare_speed_purchase_times(raw)
        self.assertFalse(result["has_qualified_choice"])
        self.assertIsNone(result["recommended_purchase_time"])
        self.assertEqual(result["frontier_purchase_times"],[])

    def test_no_purchase_is_distinct_from_no_selection(self):
        raw=fixture()
        raw["goal"]["target"]="8"
        raw["purchase_times"]=[None]
        result=compare_speed_purchase_times(raw)
        self.assertTrue(result["has_qualified_choice"])
        self.assertTrue(result["ambiguous_none_choice"])
        self.assertEqual(result["frontier_purchase_times"],[None])

    def test_invalid_candidates_and_budget_fail_closed(self):
        for times in ([],["2","2"],["2.5"],["13"],[None,None]):
            raw=fixture()
            raw["purchase_times"]=times
            with self.assertRaises(ValueError):
                compare_speed_purchase_times(raw)
        raw=fixture()
        raw["scenario"]["duration"]="10000000"
        with self.assertRaises(ValueError):
            compare_speed_purchase_times(raw)


if __name__=="__main__":
    unittest.main()
