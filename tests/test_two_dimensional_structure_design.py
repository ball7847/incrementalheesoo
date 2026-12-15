import unittest
from decimal import Decimal

from balance.two_dimensional_structure_design import search_layer_milestone_pareto


def fixture():
    return {
        "economy": {
            "currencies": {"ore": {"initial": "0", "rate": "1"}},
            "actions": {
                "miner": {"cost": {"ore": "2"}, "max_level": 1,
                          "production": {"ore": "1"}}},
        },
        "structure": {
            "milestones": {
                "m": {"requires": [
                    {"type": "currency_at_least", "id": "ore", "value": "2"}],
                    "effect": {"type": "production_multiplier", "currency": "ore",
                               "factor": "2"}}},
            "layers": {
                "new_layer": {"requires": [
                    {"type": "milestone_achieved", "id": "m"}],
                    "cost": {"ore": "4"}}},
            "automations": {
                "auto": {"requires": [
                    {"type": "layer_unlocked", "id": "new_layer"}],
                    "cost": {"ore": "2"}, "target": "miner",
                    "operation": "purchase_action", "interval": "2"}},
        },
        "duration": "10", "step": "1",
        "layer_id": "new_layer", "layer_cost_currency": "ore",
        "layer_cost_candidates": ["4", "8"],
        "milestone_id": "m", "milestone_multiplier_candidates": ["2", "3"],
        "timing_goals": [
            {"type": "layer_purchase", "id": "new_layer",
             "target": "3", "tolerance": "0"},
            {"type": "automatic_action", "id": "auto",
             "target": "6", "tolerance": "0"},
        ],
        "terminal_currency": "ore",
    }


class JointStructureDesignTests(unittest.TestCase):
    def test_joint_two_parameter_search_and_pareto_selection(self):
        result = search_layer_milestone_pareto(fixture())
        self.assertEqual(result["candidate_count"], 4)
        self.assertEqual(result["qualified_count"], 2)
        self.assertEqual(result["frontier_count"], 1)
        self.assertEqual(result["recommended_candidate"],
                         {"layer_price": "4", "milestone_multiplier": "3"})
        rows = {(row["layer_price"], row["milestone_multiplier"]): row
                for row in result["candidate_results"]}
        self.assertEqual(rows[("4", "2")]["goal_observations"][0]["observed"],
                         Decimal(3))
        self.assertEqual(rows[("8", "2")]["goal_observations"][0]["observed"],
                         Decimal(5))
        self.assertGreater(rows[("4", "3")]["terminal_balance"],
                           rows[("4", "2")]["terminal_balance"])
        self.assertFalse(result["new_content_user_approved"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_no_qualified_returns_null(self):
        scenario = fixture()
        scenario["timing_goals"][1]["target"] = "1"
        result = search_layer_milestone_pareto(scenario)
        self.assertEqual(result["status"], "no_qualified_candidate")
        self.assertIsNone(result["recommended_candidate"])

    def test_right_censor_keeps_unknown_timing(self):
        scenario = fixture()
        scenario["layer_cost_candidates"] = ["999999"]
        scenario["duration"] = "5"
        result = search_layer_milestone_pareto(scenario)
        self.assertIsNone(result["candidate_results"][0]["goal_observations"][1]["observed"])
        self.assertTrue(result["candidate_results"][0]["goal_observations"][1]["right_censored"])

    def test_rejects_unknown_effect_and_large_budget(self):
        scenario = fixture()
        scenario["structure"]["milestones"]["m"]["effect"] = "flag_only"
        with self.assertRaises(ValueError):
            search_layer_milestone_pareto(scenario)
        scenario = fixture()
        scenario["duration"] = "100000"
        with self.assertRaises(ValueError):
            search_layer_milestone_pareto(scenario)
        scenario = fixture()
        scenario["milestone_multiplier_candidates"] = ["2", "2"]
        with self.assertRaises(ValueError):
            search_layer_milestone_pareto(scenario)
        scenario = fixture()
        scenario["layer_cost_candidates"] = [4.5]
        with self.assertRaises(ValueError):
            search_layer_milestone_pareto(scenario)


if __name__ == "__main__":
    unittest.main()
