"""End-to-end mixed reset/layer/automation goals for multistage designer."""
from decimal import Decimal
from copy import deepcopy
import json
from pathlib import Path
import unittest

from balance.goal_guided_multistage_tuning import tune_multistage_growth

EXAMPLE=Path(__file__).resolve().parents[1]/"balance/examples/multistage-reset-automation-pacing.json"


class ResetAutomationPacingTests(unittest.TestCase):
    def test_two_reset_layer_gates_jointly_unlock_automatic_action(self):
        request=json.loads(EXAMPLE.read_text(encoding="utf-8"))
        original=deepcopy(request)
        report=tune_multistage_growth(request)
        self.assertEqual(request,original)
        self.assertEqual(report["recommended_id"],"stage_1_1_1")
        matched=next(x for x in report["rows"] if x["id"]=="stage_1_1_1")
        self.assertEqual([g["observed"] for g in matched["goals"]],
                         [Decimal(5),Decimal(5),Decimal(6)])
        self.assertTrue(all(g["qualified"] for g in matched["goals"]))
        self.assertGreaterEqual(matched["reset_counts_by_policy"]["automatic"]["rebirth"],1)
        stages=matched["automation_stage_observations_by_policy"]["automatic"]
        self.assertEqual(len(stages),1)
        self.assertFalse(report["original_game_parity_verified"])
        self.assertFalse(report["applied"])

    def test_partial_change_is_not_misreported_as_qualified(self):
        request=json.loads(EXAMPLE.read_text(encoding="utf-8"))
        report=tune_multistage_growth(request)
        self.assertFalse(next(x for x in report["rows"]
                              if x["id"]=="stage_1_1_2")["qualified"])
        self.assertFalse(next(x for x in report["rows"]
                              if x["id"]=="stage_1_2_1")["qualified"])


if __name__=="__main__":
    unittest.main()
