from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from balance.source_anchored_design_portfolio import audit_source_anchored_design_portfolio

PATH=Path(__file__).resolve().parents[1]/"balance/examples/source-anchored-design-portfolio.json"

def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class SourceAnchoredDesignPortfolioTests(unittest.TestCase):
    def test_source_reference_rank_distinct_from_synthetic_goals(self):
        spec=fixture()
        original=deepcopy(spec)
        report=audit_source_anchored_design_portfolio(spec)
        self.assertEqual(spec,original)
        self.assertEqual(report["status"],"source_reference_shape_observations")
        self.assertEqual(report["source_relative_interval_to_first"],
                         {"numerator":436,"denominator":165})
        self.assertEqual(report["synthetic_goal_recommended_id"],"joint")
        self.assertEqual(report["nearest_reference_shape_id_not_recommendation"],"gate_only")
        self.assertNotEqual(report["synthetic_goal_recommended_id"],
                            report["nearest_reference_shape_id_not_recommendation"])
        rows={row["candidate_id"]:row for row in report["candidate_results"]}
        self.assertEqual(rows["baseline"]["synthetic_relative_interval_to_first"],
                         {"numerator":1,"denominator":1})
        self.assertEqual(rows["joint"]["synthetic_relative_interval_to_first"],
                         {"numerator":7,"denominator":3})
        self.assertEqual(rows["joint"]["signed_ratio_difference"],
                         {"numerator":-17,"denominator":55})
        self.assertTrue(rows["joint"]["synthetic_timing_goals_qualified"])
        self.assertFalse(rows["gate_only"]["synthetic_timing_goals_qualified"])
        self.assertFalse(report["clock_conversion_performed"])
        self.assertFalse(report["source_timestamps_used_as_synthetic_targets"])
        self.assertFalse(report["original_game_parity_verified"])
        self.assertFalse(report["user_approved"])
        self.assertFalse(report["applied"])

    def test_censored_candidate_does_not_gain_imaginary_ratio(self):
        spec=fixture()
        spec["portfolio"]["scenario"]["duration"]="9"
        report=audit_source_anchored_design_portfolio(spec)
        baseline=report["candidate_results"][0]
        self.assertEqual(baseline["outcome"],"synthetic_events_right_censored")
        self.assertIsNone(baseline["synthetic_relative_interval_to_first"])
        self.assertIsNone(baseline["absolute_ratio_difference"])

    def test_rejects_cross_policy_and_missing_goal_mapping(self):
        spec=fixture()
        spec["reference"]["earlier_id"]="tpt-buy-at2-p11"
        spec["reference"]["later_id"]="tpt-buy-now-ready"
        spec["reference"]["game"]="tpt"
        with self.assertRaisesRegex(ValueError,"same-policy"):
            audit_source_anchored_design_portfolio(spec)
        spec=fixture()
        spec["reference"]["later"]["id"]="unknown_layer"
        with self.assertRaisesRegex(ValueError,"declared"):
            audit_source_anchored_design_portfolio(spec)
        spec=fixture()
        spec["reference"]["policy"]="nonexistent"
        with self.assertRaises(ValueError):
            audit_source_anchored_design_portfolio(spec)

    def test_rejects_invalid_scope(self):
        for value in ({},[],{"portfolio":{},"reference":{},"extra":1}):
            with self.assertRaises(ValueError):
                audit_source_anchored_design_portfolio(value)
        spec=fixture()
        spec["reference"]["earlier_id"]="dd-fire-unlocked"
        spec["reference"]["later_id"]="dd-first-dragon"
        with self.assertRaisesRegex(ValueError,"ordered"):
            audit_source_anchored_design_portfolio(spec)


if __name__=="__main__":
    unittest.main()
