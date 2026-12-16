from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.goal_guided_multistage_tuning import tune_multistage_growth

PATH=Path(__file__).resolve().parents[1]/"balance/examples/goal-guided-multistage-tuning.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class MultistageGrowthTests(unittest.TestCase):
    def test_three_layer_goals_need_rate_and_two_independent_gates(self):
        spec=fixture()
        before=deepcopy(spec)
        result=tune_multistage_growth(spec)
        self.assertEqual(spec,before)
        self.assertEqual(result["status"],"qualified_multistage_design")
        self.assertEqual(result["recommended_id"],"stage_2_1_1")
        self.assertEqual(result["least_edited_qualified_id"],"stage_2_1_1")
        self.assertEqual(result["grid_combinations_including_baseline"],8)
        self.assertEqual(result["evaluated_candidate_count_including_baseline"],8)
        row=next(x for x in result["rows"] if x["id"]=="stage_2_1_1")
        self.assertTrue(row["qualified"])
        self.assertEqual(row["changed_definition_count"],3)
        self.assertEqual(row["gate_thresholds"],[Decimal(6),Decimal(16)])
        self.assertEqual([g["observed"] for g in row["goals"]],
                         [Decimal(3),Decimal(8),Decimal(15)])
        self.assertFalse(result["original_game_parity_verified"])
        self.assertFalse(result["applied"])

    def test_no_rate_axis_and_no_qualified_result(self):
        spec=fixture()
        spec["tuning"].pop("rate")
        r=tune_multistage_growth(spec)
        self.assertIsNone(r["recommended_id"])
        self.assertIsNone(r["recommended_scenario"])
        self.assertEqual(r["status"],"no_qualified_multistage_design")
        self.assertEqual(r["grid_combinations_including_baseline"],4)
        self.assertTrue(all(x["rate_multiplier"] is None for x in r["rows"]))

    def test_right_censored_stage_not_fabricated(self):
        spec=fixture()
        spec["portfolio"]["scenario"]["duration"]="16"
        spec["portfolio"]["goals"][2]["target"]="15"
        r=tune_multistage_growth(spec)
        baseline=r["rows"][0]
        self.assertIsNone(baseline["total_absolute_timing_error"])
        self.assertEqual(baseline["goals"][2]["outcome"],"right_censored")
        self.assertIsNone(baseline["goals"][2]["observed"])

    def test_large_candidate_grid_and_overlapping_gates_are_rejected(self):
        spec=fixture()
        spec["tuning"]["rate"]["multipliers"]=["1","2","3","4"]
        with self.assertRaisesRegex(ValueError,"budget"):
            tune_multistage_growth(spec)
        spec=fixture()
        spec["tuning"]["gates"][1]["target"]["id"]="early_layer"
        with self.assertRaisesRegex(ValueError,"separate"):
            tune_multistage_growth(spec)
        spec=fixture()
        spec["tuning"]["gates"]=[]
        with self.assertRaises(ValueError):
            tune_multistage_growth(spec)
        spec=fixture()
        spec["tuning"]["gates"][0]["thresholds"]=["6","6"]
        with self.assertRaises(ValueError):
            tune_multistage_growth(spec)
        spec=fixture()
        spec["portfolio"]["candidates"]=[]
        with self.assertRaises(ValueError):
            tune_multistage_growth(spec)


if __name__=="__main__":
    unittest.main()
