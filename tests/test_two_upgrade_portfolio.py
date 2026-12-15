"""Two NEW upgrades on a three-policy byte-verified original TPT segment."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import patch

from balance.experiments import configured_run
from balance.model import build_model, load_config
from balance.two_upgrade_portfolio import (
    _apply_policy, _two_upgrade_model,
    original_tpt_two_upgrade_portfolio, recommend_two_upgrade_portfolio,
)

ROOT = Path(__file__).resolve().parents[1]


class OriginalTptTwoUpgradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = load_config(ROOT / "balance/examples/tpt-p11-source-cache-buy-now.json")
        cls.spec = load_config(
            ROOT / "balance/examples/tpt-original-new-unlock-upgrade-targets.json")
        cls.result = original_tpt_two_upgrade_portfolio(cls.spec)

    def test_original_three_policy_sha_verified_gate(self):
        gate = self.result["original_policy_gate"]
        self.assertEqual(set(gate), {"buy-now", "buy-at2", "no-p11"})
        self.assertTrue(all(row["external_source_sha_verified"] for row in gate.values()))
        self.assertTrue(all(row["all_observed_rows_within_tolerance"] for row in gate.values()))
        self.assertFalse(self.result["original_runtime_verified_for_new_content"])

    def test_28_pairs_of_actual_tpt_scoped_model_and_two_policies(self):
        report = self.result
        self.assertEqual(report["shortlisted_single_candidate_count"], 8)
        self.assertEqual(report["evaluated_pair_count"], 28)
        self.assertEqual(len(report["portfolio_rankings"]), 28)
        self.assertEqual(report["baseline_goal_seconds_by_policy"]["buy-now"],
                         Decimal("10.05"))
        self.assertEqual(report["baseline_goal_seconds_by_policy"]["buy-at2"],
                         Decimal("12.05"))
        self.assertFalse(report["global_optimality_proven"])
        self.assertFalse(report["automatic_balance_ready"])
        for item in report["portfolio_rankings"]:
            self.assertEqual(len(item["new_upgrades"]), 2)
            for policy in item["policies"].values():
                self.assertEqual(len(policy["original_action_purchase_impact"]),
                                 len(self.case["actions"]))
                self.assertEqual(len(policy["unlocks_seconds"]), 2)
                self.assertEqual(len(policy["individual_upgrade_goal_seconds"]), 2)
                self.assertEqual(len(policy["pair_minus_each_single_seconds"]), 2)
                for single, delta in zip(
                        policy["individual_upgrade_goal_seconds"],
                        policy["pair_minus_each_single_seconds"]):
                    if single is not None and policy["modified_goal_seconds"] is not None:
                        self.assertEqual(delta, policy["modified_goal_seconds"] - single)
                    else:
                        self.assertIsNone(delta)
                self.assertEqual(len(policy["purchases_seconds"]), 2)
                self.assertEqual(
                    set(policy["original_action_purchase_impact"]),
                    set(self.case["actions"]))
                if item["qualified"]:
                    self.assertTrue(policy["new_upgrades_both_purchased"])
                    self.assertTrue(policy["within_window"])
        if report["selected_portfolio"] is None:
            self.assertEqual(report["status"], "no_qualified_two_upgrade_portfolio")
        else:
            self.assertTrue(report["selected_portfolio"]["qualified"])

    def test_joint_simulation_is_not_independent_single_results(self):
        chosen = self.result["portfolio_rankings"][0]
        proposed = _two_upgrade_model(self.case, chosen["new_upgrades"])
        self.assertIn("__bundle_upgrade_1", proposed["actions"])
        self.assertIn("__bundle_upgrade_2", proposed["actions"])
        self.assertIn("__bundle_unlock_1", proposed["milestones"])
        self.assertIn("__bundle_unlock_2", proposed["milestones"])
        buy = _apply_policy(proposed, self.spec["policies"][0], (1, 2), "last")
        events = configured_run(buy, record_samples=False)["events"]
        new = [event["id"] for event in events if event["type"] == "purchase"
               and event["id"].startswith("__bundle_upgrade_")]
        self.assertEqual(len(new), len(set(new)))
        self.assertTrue(set(new) <= {"__bundle_upgrade_1", "__bundle_upgrade_2"})
        self.assertEqual(set(self.case["actions"]), {"p11"})

    def test_targeted_producer_eligible_in_pairs(self):
        spec = deepcopy(self.spec)
        spec["effect_mode"] = "targeted_only"
        spec["producer_targets"] = ["p11"]
        result = original_tpt_two_upgrade_portfolio(
            spec, max_single_candidates=4, max_pair_candidates=6)
        self.assertEqual(result["evaluated_pair_count"], 6)
        self.assertTrue(all(
            choice["effect"]["target_producer"] == "p11"
            for row in result["portfolio_rankings"]
            for choice in row["new_upgrades"]))

    def test_explicit_timing_constraints_are_enforced_for_both_upgrades(self):
        spec = deepcopy(self.spec)
        spec["purchase_target_seconds"] = {"buy-now": "0", "buy-at2": "0"}
        result = original_tpt_two_upgrade_portfolio(spec)
        self.assertEqual(result["status"], "no_qualified_two_upgrade_portfolio")
        self.assertIsNone(result["selected_portfolio"])

    def test_strict_work_limit_blocks_expensive_pairs(self):
        with self.assertRaisesRegex(ValueError, "Upgrade search workload limit exceeded"):
            recommend_two_upgrade_portfolio(
                self.case, self.spec, max_total_ticks=200)
        # When a verified single-candidate report is already supplied, test
        # the independent pair-level computational budget guard itself.
        from balance.upgrade_recommend import recommend_unlock_upgrade
        single = recommend_unlock_upgrade(self.case, self.spec)
        with self.assertRaisesRegex(ValueError, "bounded simulation budget"):
            recommend_two_upgrade_portfolio(
                self.case, self.spec, single_report=single, max_total_ticks=200)
        with self.assertRaisesRegex(ValueError, "candidate budget"):
            recommend_two_upgrade_portfolio(
                self.case, self.spec, max_single_candidates=17)

    def test_reserved_names_are_not_reused(self):
        sample = self.result["portfolio_rankings"][0]["new_upgrades"]
        config = deepcopy(self.case)
        config.setdefault("actions", {})["__bundle_upgrade_1"] = {
            "cost": {"points": "1"}, "production": {"points": "1"}}
        with self.assertRaisesRegex(ValueError, "Reserved bundle ID"):
            _two_upgrade_model(config, sample)

    def test_original_failure_cancels_all_pair_searches(self):
        from balance import two_upgrade_portfolio as module
        with patch.object(module, "tpt_original_upgrade_recommend", return_value={
            "status": "blocked_original_tpt_ui_baseline",
            "original_policy_gate": {"buy-now": {"external_source_sha_verified": False}}}):
            result = module.original_tpt_two_upgrade_portfolio(self.spec)
        self.assertEqual(result["status"], "blocked_original_tpt_ui_baseline")
        self.assertIsNone(result["selected_portfolio"])


if __name__ == "__main__":
    unittest.main()
