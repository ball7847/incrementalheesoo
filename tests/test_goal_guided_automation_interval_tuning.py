from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.goal_guided_automation_interval_tuning import tune_automation_execution_interval

EXAMPLE=Path(__file__).resolve().parents[1]/"balance/examples/goal-guided-automation-intervals.json"

def fixture():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class AutomationIntervalGoalTuningTests(unittest.TestCase):
    def test_interval_two_meets_first_auto_purchase_and_layer_goals(self):
        spec=fixture()
        original=deepcopy(spec)
        r=tune_automation_execution_interval(spec)
        self.assertEqual(spec,original)
        self.assertEqual(r["recommended_id"],"interval_2")
        self.assertEqual(r["status"],"qualified_interval_candidate")
        self.assertEqual(len(r["rows"]),3)
        candidate=next(row for row in r["rows"] if row["candidate_id"]=="interval_2")
        self.assertTrue(candidate["qualified"])
        self.assertEqual(candidate["automation_interval_game_seconds"],Decimal(2))
        self.assertEqual([g["observed"] for g in candidate["goals"]],
                         [Decimal(3),Decimal(6)])
        self.assertTrue(all(g["outcome"]=="within_target" for g in candidate["goals"]))
        self.assertIsNotNone(candidate["automation_stages_by_policy"]["auto"])
        self.assertEqual(r["recommended_scenario"]["structure"][
            "automations"]["auto_drill"]["interval"],"2")
        self.assertFalse(r["source_clock_mapping_performed"])
        self.assertFalse(r["applied"])

    def test_no_qualified_candidate_does_not_fabricate_solution(self):
        spec=fixture()
        spec["portfolio"]["goals"][0]["target"]="7"
        r=tune_automation_execution_interval(spec)
        self.assertEqual(r["status"],"no_qualified_interval_candidate")
        self.assertIsNone(r["recommended_id"])
        self.assertIsNone(r["recommended_scenario"])
        self.assertIsNotNone(r["closest_fully_observed_id"])

    def test_first_auto_action_unobserved_is_censored(self):
        spec=fixture()
        spec["portfolio"]["scenario"]["duration"]="2"
        r=tune_automation_execution_interval(spec)
        late=next(row for row in r["rows"] if row["candidate_id"]=="interval_3")
        self.assertEqual(late["goals"][0]["outcome"],"right_censored")
        self.assertIsNone(late["goals"][0]["observed"])
        self.assertIsNone(late["total_absolute_timing_error"])

    def test_rejects_invalid_and_off_grid_interval_candidates(self):
        for value in ({},[],{"portfolio":{},"tuning":{},"x":1}):
            with self.assertRaises(ValueError):
                tune_automation_execution_interval(value)
        spec=fixture()
        spec["tuning"]["intervals"]=["1"]
        with self.assertRaises(ValueError):
            tune_automation_execution_interval(spec)
        spec=fixture()
        spec["tuning"]["intervals"]=["1","0.5"]
        with self.assertRaises(ValueError):
            tune_automation_execution_interval(spec)
        spec=fixture()
        spec["tuning"]["intervals"]=["2","2"]
        with self.assertRaises(ValueError):
            tune_automation_execution_interval(spec)
        spec=fixture()
        spec["tuning"]["automation_id"]="unknown"
        with self.assertRaises(ValueError):
            tune_automation_execution_interval(spec)


if __name__=="__main__":
    unittest.main()
