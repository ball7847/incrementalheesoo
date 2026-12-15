"""Large linked economy adaptive candidate search regression."""
from copy import deepcopy
from decimal import Decimal
import unittest

from balance.large_fixture import synthetic_economy
from balance.large_optimizer import coordinate_economy_search


def specification(economy, *, number=13):
    paths = {"/currencies/coins/rate": ["1", "2", "3"]}
    for i in range(number - 1):
        key = f"/actions/producer_{i:02d}/production/coins"
        original = Decimal(economy["actions"][f"producer_{i:02d}"]["production"]["coins"])
        paths[key] = [str(original), str(original + 1)]
    return {
        "policies": [
            {"name": "idle-a", "mode": "idle", "priority": []},
            {"name": "idle-b", "mode": "idle", "priority": []},
        ],
        "goals": {"m40": "10", "m80": "24"},
        "variations": paths,
        "relative_tolerance": "0",
        "max_rounds": 2,
        "max_evaluations": 45,
        "comparison_currency": "coins",
        "checkpoints_seconds": ["0", "10", "24", "100"],
    }


class LargeOptimizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.economy = synthetic_economy()
        cls.spec = specification(cls.economy)
        cls.result = coordinate_economy_search(cls.economy, cls.spec)

    def test_100_action_economy_and_13_parameter_axes(self):
        report = self.result
        self.assertEqual(report["action_count"], 100)
        self.assertEqual(report["adjustable_axis_count"], 13)
        self.assertGreater(report["evaluated_candidate_count"], 13)
        self.assertLessEqual(report["evaluated_candidate_count"], 45)
        self.assertFalse(report["original_runtime_verified"])
        self.assertFalse(report["global_optimality_proven"])

    def test_concrete_qualified_number_and_both_policy_goals(self):
        result = self.result
        self.assertEqual(result["status"], "qualified_sampled_candidate")
        self.assertTrue(result["selected"]["qualified"])
        self.assertEqual(
            result["selected_numeric_changes"]["/currencies/coins/rate"]["proposed"],
            Decimal(3))
        self.assertEqual(len(result["selected_numeric_changes"]), 1)
        for policy in result["selected"]["policies"].values():
            self.assertEqual(policy["m40"]["time"], Decimal(10))
            self.assertEqual(policy["m80"]["time"], Decimal(24))
        self.assertEqual(result["baseline"]["policies"]["idle-a"]["m40"]["time"], Decimal(15))
        self.assertEqual(result["baseline"]["policies"]["idle-a"]["m80"]["time"], Decimal(35))

    def test_integration_to_full_economy_change_impact_report(self):
        impact = self.result["selected_impact"]
        self.assertIsNotNone(impact)
        self.assertEqual(impact["action_count"], 100)
        self.assertEqual(len(impact["scenarios"]), 1)
        for policy in impact["scenarios"][0]["policies"].values():
            self.assertEqual(len(policy["action_purchase_impact"]), 100)
            self.assertEqual(
                policy["checkpoint_impact"]["24"]["balance"]["delta"],
                Decimal(24))

    def test_scoring_leaves_original_if_targets_already_met(self):
        spec = deepcopy(self.spec)
        spec["goals"] = {"m40": "15", "m80": "35"}
        result = coordinate_economy_search(self.economy, spec)
        self.assertTrue(result["selected"]["qualified"])
        self.assertEqual(result["selected_numeric_changes"], {})
        self.assertIsNone(result["selected_impact"])

    def test_no_unqualified_recommendation(self):
        spec = deepcopy(self.spec)
        spec["goals"] = {"m40": "1", "m80": "2"}
        result = coordinate_economy_search(self.economy, spec)
        self.assertEqual(result["status"], "no_qualified_sampled_candidate")
        self.assertIsNone(result["selected"])
        self.assertIsNone(result["selected_numeric_changes"])
        self.assertIsNotNone(result["best_attempt"])

    def test_full_model_non_idle_policy_still_evaluated(self):
        spec = deepcopy(self.spec)
        ids = list(self.economy["actions"])
        spec["policies"] = [
            {"name": "producers-first", "mode": "priority", "priority": ids, "max_per_step": 100},
            {"name": "specials-first", "mode": "priority", "priority": ids[::-1], "max_per_step": 100},
        ]
        spec["max_evaluations"] = 16
        spec["max_rounds"] = 1
        result = coordinate_economy_search(self.economy, spec)
        self.assertEqual(result["action_count"], 100)
        self.assertEqual(set(result["baseline"]["policies"]),
                         {"producers-first", "specials-first"})
        self.assertFalse(result["original_runtime_verified"])

    def test_bad_axis_schema_and_negative_value_blocked(self):
        spec = deepcopy(self.spec)
        spec["variations"]["/currencies/coins/rate"] = ["2", "2"]
        with self.assertRaises(ValueError):
            coordinate_economy_search(self.economy, spec)
        spec = deepcopy(self.spec)
        spec["variations"]["/currencies/coins/rate"] = ["-1", "2"]
        with self.assertRaises(ValueError):
            coordinate_economy_search(self.economy, spec)
        spec = deepcopy(self.spec)
        spec["variations"] = {"/simulation/step": ["1", "2"],
                              "/currencies/coins/rate": ["1", "2"]}
        with self.assertRaisesRegex(ValueError, "Only economic"):
            coordinate_economy_search(self.economy, spec)

    def test_tight_action_tick_budget_rejected(self):
        with self.assertRaisesRegex(ValueError, "budget exceeded"):
            coordinate_economy_search(self.economy, self.spec, max_total_ticks=100)
        with self.assertRaisesRegex(ValueError, "Action count"):
            coordinate_economy_search(self.economy, self.spec, max_actions=99)

    def test_no_mutation(self):
        economy, spec = deepcopy(self.economy), deepcopy(self.spec)
        coordinate_economy_search(economy, spec)
        self.assertEqual(economy, self.economy)
        self.assertEqual(spec, self.spec)


if __name__ == "__main__":
    unittest.main()
