"""Only declared bounded rate candidates may be searched."""
from copy import deepcopy
from decimal import Decimal
import unittest

from balance.goal_guided_rate_tuning import tune_goal_rates


def template():
    return {
        "portfolio": {
            "scenario": {
                "economy": {"currencies": {"ore": {"initial":"0","rate":"1"}}},
                "structure": {"milestones": {"first_machine": {
                    "requires":[{"type":"currency_at_least","id":"ore","value":"10"}],
                    "effect":"flag_only"}}},
                "duration":"12","step":"1",
            },
            "policies":[{"id":"idle","auto_purchase":False,
                         "auto_activate":False,"manual_action_schedule":[],
                         "reset_schedule":[]}],
            "goals":[{"policy":"idle","type":"milestone","id":"first_machine",
                      "occurrence":1,"target":"5","tolerance":"0"}],
            "terminal_currency":"ore","accelerated":True,
            "max_evaluations_per_run":100,
        },
        "tuning":{"target":{"kind":"currency_rate","id":"ore"},
                  "multipliers":["0.5","1","2","3"]},
    }


class GoalGuidedRateTuningTests(unittest.TestCase):
    def test_candidate_proposes_target_time_without_mutating_input(self):
        spec=template()
        original=deepcopy(spec)
        r=tune_goal_rates(spec)
        self.assertEqual(spec,original)
        self.assertEqual(r["recommended_id"],"rate_variant_3")
        self.assertEqual(r["status"],"qualified_candidate_found")
        self.assertEqual(len(r["rows"]),4)
        selected=next(x for x in r["rows"] if x["id"]==r["recommended_id"])
        self.assertEqual(selected["rate"],Decimal("2"))
        self.assertEqual(selected["total_absolute_timing_error"],0)
        self.assertEqual(selected["policy_outcomes"]["idle"]["goal_observations"][0]["observed"],5)
        self.assertFalse(r["user_approved"])
        self.assertFalse(r["applied"])

    def test_no_qualified_candidate_does_not_claim_a_recommendation(self):
        spec=template()
        spec["portfolio"]["goals"][0]["target"]="7"
        spec["tuning"]["multipliers"]=["2","3"]
        report=tune_goal_rates(spec)
        self.assertEqual(report["status"],"no_qualified_tuning")
        self.assertIsNone(report["recommended_id"])
        self.assertIsNone(report["recommended_scenario"])
        self.assertIsNotNone(report["closest_fully_observed_id"])

    def test_action_production_target_is_distinct_from_currency_rate(self):
        spec=template()
        econ=spec["portfolio"]["scenario"]["economy"]
        econ["currencies"]["ore"]["rate"]="0"
        econ["currencies"]["ore"]["initial"]="1"
        econ["actions"]={"miner":{"cost":{"ore":"1"}, "production":{"ore":"1"},
                                    "max_level":1}}
        spec["portfolio"]["policies"][0]["manual_action_schedule"]=[{"time":"0","id":"miner"}]
        spec["portfolio"]["scenario"]["structure"]["milestones"]["first_machine"][
            "requires"][0]["value"]="8"
        spec["portfolio"]["goals"][0]["target"]="4"
        spec["tuning"]["target"]={"kind":"action_production","id":"miner","currency":"ore"}
        spec["tuning"]["multipliers"]=["1","2"]
        report=tune_goal_rates(spec)
        self.assertEqual(report["recommended_id"],"rate_variant_2")
        self.assertEqual(report["recommended_scenario"]["economy"]["currencies"]["ore"]["rate"],"0")
        self.assertEqual(report["recommended_scenario"]["economy"]["actions"]["miner"]["production"]["ore"],"2")

    def test_wrong_and_unbounded_inputs_rejected(self):
        for raw in ({},[],{"portfolio":{},"tuning":{},"other":1}):
            with self.assertRaises(ValueError):
                tune_goal_rates(raw)
        for multipliers in ([],["1"],["0","2"],["2","2"],
                            ["-1","2"],["2"]*13):
            spec=template()
            spec["tuning"]["multipliers"]=multipliers
            with self.assertRaises(ValueError):
                tune_goal_rates(spec)
        spec=template()
        spec["tuning"]["target"]["id"]="unknown"
        with self.assertRaises(ValueError):
            tune_goal_rates(spec)
        spec=template()
        spec["portfolio"]["candidates"]=[]
        with self.assertRaises(ValueError):
            tune_goal_rates(spec)


if __name__=="__main__":
    unittest.main()
