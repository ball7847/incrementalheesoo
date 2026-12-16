from copy import deepcopy
from decimal import Decimal
import unittest

from balance.goal_guided_gate_tuning import tune_goal_gates


def sample():
    return {
        "portfolio": {
            "scenario": {
                "economy":{"currencies":{
                    "ore":{"initial":"0","rate":"1"},
                    "core":{"initial":"0","rate":"0"}}},
                "structure":{"layers":{"second_layer":{"requires":[
                    {"type":"currency_at_least","id":"ore","value":"10"}]}}},
                "duration":"12","step":"1",
            },
            "policies":[{"id":"idle","auto_purchase":False,"auto_activate":False,
                         "manual_action_schedule":[],"reset_schedule":[]}],
            "goals":[{"policy":"idle","type":"layer_unlock","id":"second_layer",
                      "occurrence":1,"target":"5","tolerance":"0"}],
            "terminal_currency":"ore","accelerated":True,
            "max_evaluations_per_run":100,
        },
        "tuning":{"gate":{"group":"layers","id":"second_layer",
                          "condition_index":0},
                  "thresholds":["5","8","10","15"]},
    }


class GoalGateTuningTests(unittest.TestCase):
    def test_goal_layer_unlock_tuning_exact_without_input_mutation(self):
        spec=sample()
        original=deepcopy(spec)
        result=tune_goal_gates(spec)
        self.assertEqual(spec,original)
        self.assertEqual(result["recommended_id"],"gate_variant_1")
        self.assertEqual(result["recommended_scenario"]["structure"]["layers"][
            "second_layer"]["requires"][0]["value"],"5")
        self.assertEqual(len(result["rows"]),4)
        self.assertEqual(next(x for x in result["rows"] if x["id"]=="gate_variant_1")[
            "goal_observations"][0]["observed"],Decimal(5))
        self.assertFalse(result["user_approved"])
        self.assertFalse(result["applied"])

    def test_reset_threshold_changes_actual_reset_time(self):
        spec=sample()
        struct=spec["portfolio"]["scenario"]["structure"]
        struct.pop("layers")
        struct["resets"]={"rebirth":{
            "requires":[{"type":"currency_at_least","id":"ore","value":"10"}],
            "reset_currencies":["ore"],"reward_currency":"core",
            "reward_amount":"1"}}
        policy=spec["portfolio"]["policies"][0]
        policy["automatic_reset_policy"]=[{"id":"rebirth","earliest_time":"0",
                                          "min_interval":"1","max_executions":1}]
        goal=spec["portfolio"]["goals"][0]
        goal.update(type="automatic_reset",id="rebirth")
        spec["tuning"]["gate"].update(group="resets",id="rebirth")
        out=tune_goal_gates(spec)
        self.assertEqual(out["recommended_id"],"gate_variant_1")
        self.assertEqual(next(x for x in out["rows"] if x["id"]=="gate_variant_1")[
            "goal_observations"][0]["observed"],Decimal(5))

    def test_no_qualifier_keeps_closest_observation_separate(self):
        spec=sample()
        spec["portfolio"]["goals"][0]["target"]="7"
        spec["tuning"]["thresholds"]=["5","10"]
        out=tune_goal_gates(spec)
        self.assertIsNone(out["recommended_id"])
        self.assertEqual(out["status"],"no_qualified_gate_tuning")
        self.assertEqual(out["closest_fully_observed_id"],"gate_variant_1")
        self.assertIsNone(out["recommended_scenario"])

    def test_rejects_unsupported_predicate_and_duplicate_threshold(self):
        for bad in ({},[],{"portfolio":{},"tuning":{},"override":True}):
            with self.assertRaises(ValueError):
                tune_goal_gates(bad)
        for choices in ([],["10"],["0","5"],["5","5"],["1"]*13):
            spec=sample()
            spec["tuning"]["thresholds"]=choices
            with self.assertRaises(ValueError):
                tune_goal_gates(spec)
        spec=sample()
        spec["portfolio"]["scenario"]["structure"]["layers"]["second_layer"][
            "requires"][0]={"type":"layer_unlocked","id":"another"}
        with self.assertRaises(ValueError):
            tune_goal_gates(spec)
        spec=sample()
        spec["tuning"]["gate"]["condition_index"]=1
        with self.assertRaises(ValueError):
            tune_goal_gates(spec)


if __name__ == "__main__":
    unittest.main()
