from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest
from balance.reset_reward_curve_prototypes import propose_reset_reward_curves

P=Path(__file__).resolve().parents[1]/"balance/examples/reset-reward-curve-prototypes.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class ResetRewardCurveSearchTests(unittest.TestCase):
    def test_curve_reaches_two_distinct_layer_and_milestone_targets(self):
        raw=fixture()
        original=deepcopy(raw)
        result=propose_reset_reward_curves(raw)
        self.assertEqual(raw,original)
        self.assertEqual(result["enumerated_count"],4)
        self.assertEqual(result["candidate_count"],4)
        self.assertTrue(result["portfolio_result"]["recommended_id"])
        self.assertEqual(result["recommended_formula"]["divisor"],"5")
        self.assertEqual(result["recommended_formula"]["power"],2)
        chosen=next(c for c in result["portfolio_result"]["candidate_results"]
                    if c["id"]==result["portfolio_result"]["recommended_id"])
        self.assertTrue(chosen["qualified"])
        self.assertEqual(chosen["policies"]["autoreset"]["reset_counts"],{"rebirth":2})
        self.assertEqual(chosen["policies"]["autoreset"]["terminal_balance"],Decimal(8))
        self.assertEqual(chosen["class"],"A")
        self.assertFalse(result["original_game_parity_verified"])

    def test_fixed_vs_hybrid_identical_goal_observations(self):
        raw=fixture()
        a=propose_reset_reward_curves(raw)["portfolio_result"]
        raw["portfolio"]["accelerated"]=False
        b=propose_reset_reward_curves(raw)["portfolio_result"]
        self.assertEqual(a["recommended_id"],b["recommended_id"])
        for x,y in zip(a["candidate_results"],b["candidate_results"]):
            self.assertEqual(x["policies"]["autoreset"]["goal_observations"],
                             y["policies"]["autoreset"]["goal_observations"])

    def test_rejects_unapproved_parameters(self):
        for field,value in (("power_options",[0]),("divisor_options",["0"]),
                            ("minimum_options",["0.5"])):
            raw=fixture()
            raw["design"][field]=value
            with self.assertRaises(ValueError):
                propose_reset_reward_curves(raw)
        raw=fixture()
        raw["design"]["divisor_options"]=["1","2","3","4","5","6","7"]
        with self.assertRaisesRegex(ValueError,"12"):
            propose_reset_reward_curves(raw)

    def test_missing_reset_source_is_not_guessed(self):
        raw=fixture()
        raw["design"]["source_currency"]="core"
        with self.assertRaises(ValueError):
            propose_reset_reward_curves(raw)
