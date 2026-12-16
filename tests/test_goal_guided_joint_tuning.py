from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.goal_guided_joint_tuning import tune_joint_growth

EXAMPLE=Path(__file__).resolve().parents[1]/"balance/examples/goal-guided-joint-tuning.json"


def sample():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class JointGrowthTuningTests(unittest.TestCase):
    def test_two_layer_timing_targets_need_both_axes(self):
        spec=sample()
        original=deepcopy(spec)
        report=tune_joint_growth(spec)
        self.assertEqual(spec,original)
        self.assertEqual(report["recommended_id"],"joint_2_1")
        self.assertEqual(report["status"],"qualified_joint_candidate")
        choice=next(r for r in report["rows"] if r["id"]=="joint_2_1")
        self.assertEqual(choice["rate_multiplier"],Decimal(2))
        self.assertEqual(choice["gate_threshold"],Decimal(6))
        self.assertEqual(choice["class"],"A")
        self.assertEqual(choice["observed_goal_count"],2)
        self.assertEqual([g["observed"] for g in choice["goal_observations"]],
                         [Decimal(3),Decimal(10)])
        self.assertTrue(all(g["qualified"] for g in choice["goal_observations"]))
        self.assertEqual(report["recommended_scenario"]["economy"][
            "currencies"]["ore"]["rate"],"2")
        self.assertEqual(report["recommended_scenario"]["structure"][
            "layers"]["first_layer"]["requires"][0]["value"],"6")
        self.assertFalse(report["applied"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_one_axis_is_insufficient_for_joint_targets(self):
        spec=sample()
        spec["rate"]["multipliers"]=["1"]
        result=tune_joint_growth(spec)
        self.assertIsNone(result["recommended_id"])
        self.assertIsNone(result["recommended_scenario"])
        self.assertIsNotNone(result["closest_fully_observed_id"])
        self.assertEqual(result["status"],"no_qualified_joint_candidate")

    def test_missing_goal_time_is_not_zero(self):
        spec=sample()
        spec["portfolio"]["scenario"]["duration"]="12"
        spec["rate"]["multipliers"]=["1"]
        spec["gate"]["thresholds"]=["6","10"]
        result=tune_joint_growth(spec)
        baseline=next(x for x in result["rows"] if x["id"]=="baseline")
        self.assertIsNone(baseline["total_absolute_timing_error"])
        self.assertLess(baseline["observed_goal_count"],baseline["total_goal_count"])

    def test_28_game_days_two_layer_goals_with_bounded_jump_budget(self):
        long_spec=json.loads((EXAMPLE.parent/"goal-guided-joint-multiweek.json").read_text(encoding="utf-8"))
        result=tune_joint_growth(long_spec)
        self.assertEqual(result["recommended_id"],"joint_2_2")
        choice=next(x for x in result["rows"] if x["id"]=="joint_2_2")
        self.assertEqual([g["observed"] for g in choice["goal_observations"]],
                         [Decimal(172800),Decimal(604800)])
        self.assertTrue(choice["qualified"])
        self.assertFalse(result["original_game_parity_verified"])

    def test_invalid_budget_and_predicate_rejected(self):
        for raw in ({},[],{"portfolio":{},"rate":{},"gate":{},"override":1}):
            with self.assertRaises(ValueError):
                tune_joint_growth(raw)
        spec=sample()
        spec["rate"]["multipliers"]=["1","2","3","4"]
        spec["gate"]["thresholds"]=["5","6","7","8"]
        with self.assertRaisesRegex(ValueError,"budget"):
            tune_joint_growth(spec)
        spec=sample()
        spec["gate"]["target"]["condition_index"]=1
        with self.assertRaises(ValueError):
            tune_joint_growth(spec)
        spec=sample()
        spec["gate"]["thresholds"]=["6","6"]
        with self.assertRaises(ValueError):
            tune_joint_growth(spec)
        spec=sample()
        spec["rate"]["multipliers"]=["1"]
        spec["gate"]["thresholds"]=["10"]
        with self.assertRaises(ValueError):
            tune_joint_growth(spec)


if __name__ == "__main__":
    unittest.main()
