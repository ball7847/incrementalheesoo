"""Two-layer economy integration: actual state transitions, no source-game claims."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import unittest

from balance.experiments import configured_run
from balance.model import build_model, load_config
from balance.goal_events import validate_goal, goal_times
from balance.policy_portfolio import policy_portfolio
from balance.reporting import dependency_graph

ROOT = Path(__file__).resolve().parents[1]
ECONOMY = ROOT / "balance/examples/two-layer-prestige-economy.json"
POLICIES = ROOT / "balance/examples/two-layer-policies.json"


class TwoPrestigeLayersTest(unittest.TestCase):
    def setUp(self):
        self.economy = load_config(ECONOMY)
        self.policies = load_config(POLICIES)

    def test_model_has_two_currency_and_reset_tiers(self):
        model = build_model(self.economy)
        self.assertEqual(len(model.prestiges), 2)
        self.assertEqual(len(model.currencies), 4)
        self.assertEqual(model.prestiges["smelt"].reset_currencies, ("ore",))
        self.assertEqual(model.prestiges["transcend"].reset_currencies, ("crystals",))
        self.assertNotIn("cores", model.prestiges["transcend"].reset_currencies)
        self.assertNotIn("insight", model.prestiges["smelt"].reset_currencies)
        dot = dependency_graph(self.economy)
        self.assertIn('"smelt" -> "cores" [label="reward"]', dot)
        self.assertIn('"transcend" -> "insight" [label="reward"]', dot)
        self.assertIn('"cores" -> "ore" [label="boosts rate"]', dot)

    def test_original_simulator_reaches_both_layers_in_order(self):
        original = deepcopy(self.economy)
        result = configured_run(self.economy, record_samples=True)
        self.assertEqual(original, self.economy)
        label_names = ["prestige:smelt#1", "purchase:refinery#1",
                       "prestige:transcend#1", "prestige:transcend#2"]
        times = goal_times(result, {key: validate_goal(self.economy, key) for key in label_names})
        self.assertTrue(all(times.values()), times)
        self.assertLess(times["prestige:smelt#1"], times["purchase:refinery#1"])
        self.assertLess(times["purchase:refinery#1"], times["prestige:transcend#1"])
        self.assertLess(times["prestige:transcend#1"], times["prestige:transcend#2"])
        self.assertLessEqual(times["prestige:transcend#2"], Decimal(90))
        self.assertLess(times["prestige:smelt#1"], result["milestones"]["insight_unlocked"])
        self.assertGreaterEqual(result["samples"][-1]["balances"]["cores"], Decimal(1))
        self.assertGreaterEqual(result["samples"][-1]["balances"]["insight"], Decimal(1))
        self.assertTrue(result["milestones"]["core_unlocked"] <=
                        result["milestones"]["crystal_access"] <=
                        result["milestones"]["insight_unlocked"])

    def test_policies_share_identical_start_and_retain_nonarrival(self):
        report = policy_portfolio(self.economy, self.policies["policies"],
                                  self.policies["goals"], self.policies["recovery"])
        self.assertEqual(report["policy_count"], 3)
        primary, reinvest, idle = report["policies"]
        self.assertIsNotNone(primary["goal_times"]["prestige:smelt#1"])
        self.assertIsNotNone(primary["goal_times"]["prestige:transcend#1"])
        self.assertIsNotNone(primary["rate_recovery"]["reset_time"])
        self.assertGreaterEqual(len(primary["prestige_cycle_intervals_seconds"]["transcend"]), 1)
        self.assertIsNone(idle["goal_times"]["prestige:smelt#1"])
        self.assertFalse(idle["meets_all_deadlines"])
        self.assertEqual(idle["rate_recovery"]["status"], "reset_not_observed")
        self.assertFalse(report["original_runtime_verified"])
        self.assertFalse(report["automatic_balance_ready"])

    def test_reset_reward_preservation_across_top_tier(self):
        result = configured_run(self.economy, record_samples=True)
        events = result["events"]
        top = next(event for event in events if event["type"] == "prestige" and event["id"] == "transcend")
        index = next(i for i, sample in enumerate(result["samples"]) if sample["time"] == top["time"])
        after = result["samples"][index]["balances"]
        self.assertGreaterEqual(after["insight"], Decimal(1))
        self.assertGreaterEqual(after["cores"], Decimal(1))
        self.assertEqual(after["crystals"], Decimal(0))
        self.assertGreaterEqual(len([event for event in events if event["type"] == "prestige" and event["id"] == "smelt"]), 1)


if __name__ == "__main__":
    unittest.main()
