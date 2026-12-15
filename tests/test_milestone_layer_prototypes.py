from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest
from balance.milestone_layer_prototypes import propose_milestone_layer_pair

P=Path(__file__).resolve().parents[1]/"balance/examples/milestone-layer-prototypes.json"

def spec():return json.loads(P.read_text(encoding="utf-8"))

class MilestoneLayerPrototypeTests(unittest.TestCase):
    def test_new_milestone_and_layer_are_evaluated_together(self):
        raw=spec()
        before=deepcopy(raw)
        result=propose_milestone_layer_pair(raw)
        self.assertEqual(raw,before)
        self.assertEqual(result["candidate_count"],8)
        self.assertEqual(result["declared_combinations"],8)
        chosen=result["portfolio_result"]["recommended_id"]
        self.assertIsNotNone(chosen)
        candidate=next(c for c in result["portfolio_result"]["candidate_results"] if c["id"]==chosen)
        self.assertTrue(candidate["qualified"])
        self.assertEqual(candidate["policies"]["idle"]["goal_observations"][0]["observed"],Decimal(3))
        self.assertEqual(candidate["policies"]["idle"]["goal_observations"][1]["observed"],Decimal(3))
        self.assertEqual(candidate["class"],"B")
        self.assertEqual(result["recommended_changes"][0]["group"],"milestones")
        self.assertEqual(result["recommended_changes"][1]["group"],"layers")
        self.assertFalse(result["new_content_user_approved"])

    def test_fixed_and_hybrid_same_recommendation(self):
        raw=spec()
        a=propose_milestone_layer_pair(raw)["portfolio_result"]
        raw["portfolio"]["accelerated"]=False
        b=propose_milestone_layer_pair(raw)["portfolio_result"]
        self.assertEqual(a["recommended_id"],b["recommended_id"])
        self.assertEqual(a["frontier_ids"],b["frontier_ids"])

    def test_unknown_currency_and_colliding_name(self):
        for field,value in (("currency","invalid"),("layer_id","ore"),
                            ("milestone_id","deep_layer")):
            raw=spec()
            raw["pair"][field]=value
            if field=="milestone_id":
                raw["portfolio"]["scenario"]["structure"]["layers"]={"deep_layer":{}}
            with self.assertRaises(ValueError):
                propose_milestone_layer_pair(raw)

    def test_large_grid_fails_without_truncation(self):
        raw=spec()
        raw["pair"]["threshold_options"]=["1","2","3","4"]
        with self.assertRaisesRegex(ValueError,"12"):
            propose_milestone_layer_pair(raw)

    def test_invalid_cost_or_multiplier_is_rejected(self):
        raw=spec()
        raw["pair"]["layer_cost_options"]=[{"unknown":"2"}]
        with self.assertRaises(ValueError):
            propose_milestone_layer_pair(raw)
        raw=spec()
        raw["pair"]["multiplier_options"]=["0.5"]
        with self.assertRaises(ValueError):
            propose_milestone_layer_pair(raw)
