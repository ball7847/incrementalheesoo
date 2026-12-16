"""Regression guard for the single-request goal-guided design brief."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.goal_guided_design_brief import review_growth_brief

EXAMPLE = Path(__file__).resolve().parents[1] / "balance/examples/goal-guided-joint-tuning.json"


def fixture():
    base=json.loads(EXAMPLE.read_text(encoding="utf-8"))
    return {"portfolio": base["portfolio"],
            "tuning": {"rate": base["rate"], "gate": base["gate"],
                       "include_joint": True}}


class DesignBriefTests(unittest.TestCase):
    def test_single_comparison_recommends_joint_for_two_layer_goals(self):
        request=fixture()
        unchanged=deepcopy(request)
        result=review_growth_brief(request)
        self.assertEqual(request,unchanged)
        self.assertEqual(result["status"],"qualified_design_proposal")
        self.assertEqual(result["comparison_scope"],"one_common_synthetic_portfolio")
        self.assertEqual(result["candidate_count_including_baseline"],4)
        self.assertEqual(result["recommended_id"],"joint_2_1")
        self.assertEqual(result["least_edited_qualified_id"],"joint_2_1")
        self.assertEqual(len([r for r in result["rows"] if r["qualified"]]),1)
        joint=next(r for r in result["rows"] if r["id"]=="joint_2_1")
        self.assertEqual(joint["changed_definition_count"],2)
        self.assertEqual(joint["total_absolute_timing_error"],Decimal(0))
        self.assertEqual([r["observed"] for r in joint["goals"]],[Decimal(3),Decimal(10)])
        self.assertTrue(all(x["outcome"]=="within_target" for x in joint["goals"]))
        self.assertFalse(result["original_game_parity_verified"])
        self.assertFalse(result["real_world_timing_verified"])
        self.assertFalse(result["applied"])

    def test_single_rate_axis_and_no_forced_joint(self):
        request=fixture()
        request["tuning"].pop("gate")
        request["tuning"].pop("include_joint")
        result=review_growth_brief(request)
        self.assertEqual(result["candidate_count_including_baseline"],2)
        self.assertEqual([r["strategy"] for r in result["rows"]],["baseline","rate_only"])
        self.assertIsNone(result["recommended_id"])
        self.assertIsNotNone(result["closest_fully_observed_id"])

    def test_missing_events_are_censored_never_assigned_fake_time(self):
        request=fixture()
        request["portfolio"]["scenario"]["duration"]="12"
        output=review_growth_brief(request)
        baseline=output["rows"][0]
        self.assertFalse(baseline["all_goals_observed"])
        self.assertTrue(any(g["outcome"]=="right_censored" and g["observed"] is None
                            for g in baseline["goals"]))
        self.assertIsNone(baseline["total_absolute_timing_error"])

    def test_gate_only_axis(self):
        request=fixture()
        request["tuning"].pop("rate")
        request["tuning"].pop("include_joint")
        report=review_growth_brief(request)
        self.assertEqual([r["strategy"] for r in report["rows"]],["baseline","gate_only"])
        self.assertIsNone(report["recommended_id"])

    def test_invalid_axes_and_candidate_budget_rejected(self):
        for item in ({},[],{"portfolio":{},"tuning":{},"other":1}):
            with self.assertRaises(ValueError):
                review_growth_brief(item)
        request=fixture()
        request["tuning"].pop("gate")
        with self.assertRaises(ValueError):
            review_growth_brief(request)
        request=fixture()
        request["tuning"]["rate"]["multipliers"]=["1","2","3","4"]
        request["tuning"]["gate"]["thresholds"]=["6","7","8","9","10"]
        with self.assertRaisesRegex(ValueError,"twelve"):
            review_growth_brief(request)
        request=fixture()
        request["tuning"]["rate"]["multipliers"]=["2","2"]
        with self.assertRaises(ValueError):
            review_growth_brief(request)
        request=fixture()
        request["tuning"]["gate"]["target"]["condition_index"]=999
        with self.assertRaises(ValueError):
            review_growth_brief(request)
        request=fixture()
        request["portfolio"]["candidates"]=[]
        with self.assertRaises(ValueError):
            review_growth_brief(request)


if __name__ == "__main__":
    unittest.main()
