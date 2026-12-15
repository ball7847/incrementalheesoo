import copy
import json
from pathlib import Path
import unittest

from balance.automation_stage_observations import collect_automation_stages
from balance.automation_stage_portfolio_audit import audit_automation_stage_portfolio

PATH=Path(__file__).resolve().parents[1]/"balance/examples/automation-stage-policy-audit.json"


def fixture():
    return json.loads(PATH.read_text(encoding="utf-8"))


class AutomationStageObservationTests(unittest.TestCase):
    def test_actual_unlock_acquisition_activation_and_purchase(self):
        spec=fixture()
        original=copy.deepcopy(spec)
        report=audit_automation_stage_portfolio(spec)
        self.assertEqual(spec,original)
        candidate=next(x for x in report["candidate_results"]
                       if x["candidate_id"]=="with_auto")
        policy=next(p for p in candidate["policies"] if p["policy_id"]=="buy_auto")
        rows=policy["stage_rows"]
        self.assertEqual(len(rows),1)
        row=rows[0]
        self.assertIsNotNone(row["first_unlock_game_seconds"])
        self.assertIsNotNone(row["first_acquisition_game_seconds"])
        self.assertIsNotNone(row["first_activation_game_seconds"])
        self.assertIsNotNone(row["first_successful_purchase_game_seconds"])
        self.assertGreater(row["successful_purchase_events"],0)
        self.assertFalse(row["manual_input_replacement_proven"])
        self.assertFalse(report["original_game_parity_verified"])

    def test_policy_without_buying_auto_is_censored_not_impossible(self):
        report=audit_automation_stage_portfolio(fixture())
        row=next(x for x in report["candidate_results"] if
                 x["candidate_id"]=="with_auto")
        manual=next(p for p in row["policies"] if p["policy_id"]=="manual_only")
        stage=manual["stage_rows"][0]
        self.assertIsNone(stage["first_acquisition_game_seconds"])
        self.assertIsNone(stage["first_successful_purchase_game_seconds"])
        self.assertEqual(stage["right_censored_at_game_seconds"],12)

    def test_baseline_without_automation_has_empty_stage_rows(self):
        report=audit_automation_stage_portfolio(fixture())
        baseline=next(x for x in report["candidate_results"]
                      if x["candidate_id"]=="baseline")
        row=next(p for p in baseline["policies"] if p["policy_id"]=="buy_auto")
        self.assertEqual(row["status"],"executed")
        self.assertEqual(row["stage_rows"],[])

    def test_invalid_event_lifecycle_rejected(self):
        structure={"automations":{"x":{"target":"drill"}}}
        with self.assertRaisesRegex(ValueError,"without observed"):
            collect_automation_stages(structure,[
                {"type":"automatic_action","time":3,"id":"x","levels_bought":1}],12)
        with self.assertRaisesRegex(ValueError,"Unknown automation"):
            collect_automation_stages(structure,[
                {"type":"automation_unlock","time":1,"id":"y"}],12)

if __name__=="__main__":
    unittest.main()
