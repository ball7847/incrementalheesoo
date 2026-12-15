"""100-action interconnected economy audit regression and validation."""
from copy import deepcopy
from decimal import Decimal
import unittest

from balance.large_fixture import synthetic_economy, default_impact_spec
from balance.large_impact import large_economy_impact


class LargeImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.economy = synthetic_economy()
        cls.spec = default_impact_spec(cls.economy)
        cls.report = large_economy_impact(cls.economy, cls.spec)

    def test_100_actions_all_participate_in_same_engine(self):
        result = self.report
        self.assertEqual(result["action_count"], 100)
        self.assertEqual(result["currency_count"], 3)
        self.assertEqual(result["milestone_count"], 4)
        self.assertEqual(result["prestige_count"], 1)
        self.assertEqual(len(result["scenarios"]), 2)
        self.assertEqual(result["policy_names"], ["producers-first", "specials-first"])
        self.assertEqual(result["estimated_simulated_ticks"], 606)
        self.assertFalse(result["original_runtime_verified"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_per_action_purchase_impact_is_complete_and_consistent(self):
        result = self.report
        for scenario in result["scenarios"]:
            for name, comparison in scenario["policies"].items():
                by_action = comparison["action_purchase_impact"]
                self.assertEqual(len(by_action), 100)
                self.assertEqual(sum(row["after"] for row in by_action.values()),
                                 comparison["modified_purchase_event_count"])
                baseline = result["baseline"][name]
                self.assertEqual(sum(baseline["purchase_counts"].values()),
                                 baseline["purchase_events"])
                self.assertEqual(
                    sorted(set(baseline["purchase_counts"]) -
                           set(baseline["unbought_action_ids"])),
                    sorted(action for action, times in baseline["purchase_counts"].items()
                           if times > 0))

    def test_production_change_has_measurable_impact_at_checkpoints(self):
        scenarios = {row["name"]: row for row in self.report["scenarios"]}
        higher = scenarios["higher-base-production"]
        self.assertEqual(higher["parameter_changes"]["/currencies/coins/rate"]["delta"],
                         Decimal(1))
        for policy in higher["policies"].values():
            start = policy["checkpoint_impact"]["0"]
            self.assertGreaterEqual(start["production_per_second"]["delta"], Decimal(1))
            self.assertEqual(start["balance"]["delta"], Decimal(0))
            self.assertEqual(len(policy["checkpoint_impact"]), 4)

    def test_goal_null_and_delta_conventions(self):
        for scenario in self.report["scenarios"]:
            for policy in scenario["policies"].values():
                self.assertEqual(set(policy["goal_impact"]), {"m40", "m80"})
                for item in policy["goal_impact"].values():
                    if item["modified"] is None or item["baseline"] is None:
                        self.assertIsNone(item["delta_seconds"])
                    else:
                        self.assertEqual(item["delta_seconds"],
                                         item["modified"] - item["baseline"])

    def test_invalid_economic_change_rejected(self):
        spec = deepcopy(self.spec)
        spec["scenarios"][0]["changes"] = {"/actions/not_real/cost/coins": "3"}
        with self.assertRaisesRegex(ValueError, "Invalid numeric model parameter"):
            large_economy_impact(self.economy, spec)
        spec["scenarios"][0]["changes"] = {"/actions/producer_00/max_level": "1.5"}
        with self.assertRaisesRegex(ValueError, "Expected an integer"):
            large_economy_impact(self.economy, spec)

    def test_duplicate_checkpoints_and_policy_names_rejected(self):
        spec = deepcopy(self.spec)
        spec["checkpoints_seconds"] = ["0", "0"]
        with self.assertRaisesRegex(ValueError, "strictly ordered"):
            large_economy_impact(self.economy, spec)
        spec = deepcopy(self.spec)
        spec["policies"][1]["name"] = spec["policies"][0]["name"]
        with self.assertRaisesRegex(ValueError, "unique names"):
            large_economy_impact(self.economy, spec)

    def test_workload_guard_uses_action_count_times_ticks(self):
        with self.assertRaisesRegex(ValueError, "simulated ticks"):
            large_economy_impact(self.economy, self.spec, max_total_ticks=100)
        with self.assertRaisesRegex(ValueError, "above declared limit"):
            large_economy_impact(self.economy, self.spec, max_actions=99)

    def test_inputs_immutable(self):
        economy = deepcopy(self.economy)
        spec = deepcopy(self.spec)
        large_economy_impact(economy, spec)
        self.assertEqual(economy, self.economy)
        self.assertEqual(spec, self.spec)

    def test_milestones_and_linked_currencies_can_be_simulated_at_120_actions(self):
        economy = synthetic_economy(producers=40, upgrades=60, specials=20, duration=30)
        spec = default_impact_spec(economy)
        spec["checkpoints_seconds"] = ["0", "30"]
        spec["goals"] = {"m40": "20", "m80": "30"}
        report = large_economy_impact(economy, spec)
        self.assertEqual(report["action_count"], 120)
        self.assertEqual(len(report["scenarios"][0]["policies"]["producers-first"][
                             "action_purchase_impact"]), 120)


if __name__ == "__main__":
    unittest.main()
