import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_design_portfolio import evaluate_design_portfolio


def fixture():
    path = Path(__file__).resolve().parents[1] / "balance/examples/structural-design-portfolio.json"
    return json.loads(path.read_text(encoding="utf-8"))


class StructuralPortfolioTests(unittest.TestCase):
    def test_joint_a_b_c_qualification_and_ablations(self):
        spec = fixture()
        original = copy.deepcopy(spec)
        report = evaluate_design_portfolio(spec)
        self.assertEqual(spec, original)
        self.assertEqual(report["recommended_id"], "mixed")
        self.assertEqual(report["frontier_ids"], ["mixed"])
        rows = {r["id"]: r for r in report["candidate_results"]}
        self.assertEqual([r["class"] for r in rows.values()], ["A", "B", "C"])
        self.assertTrue(report["baseline"]["policies"]["auto"]["goal_observations"][0]["content_absent"])
        self.assertFalse(report["baseline"]["qualified"])
        self.assertEqual(rows["add_auto"]["policies"]["auto"]["goal_observations"][0]["observed"], Decimal(3))
        self.assertEqual(rows["mixed"]["policies"]["auto"]["goal_observations"][0]["observed"], Decimal(2))
        self.assertTrue(rows["mixed"]["qualified"])
        self.assertEqual(len(rows["mixed"]["ablations"]), 2)
        removal = rows["mixed"]["ablations"][0]
        self.assertEqual(removal["comparison"]["auto"]["goal_time_deltas"][0]["delta"], Decimal(-1))
        self.assertFalse(removal["without"]["qualified"])
        self.assertIsNone(rows["mixed"]["ablations"][1]["comparison"]["auto"]["goal_time_deltas"][0]["delta"])
        self.assertIsNone(report["human_clicks_saved"])
        self.assertFalse(report["automatic_balance_ready"])
        self.assertFalse(report["new_content_user_approved"])

    def test_fixed_hybrid_observations_equal(self):
        spec = fixture()
        fast = evaluate_design_portfolio(spec)
        spec["accelerated"] = False
        slow = evaluate_design_portfolio(spec)
        for a, b in zip(fast["candidate_results"], slow["candidate_results"]):
            self.assertEqual(a["qualified"], b["qualified"])
            self.assertEqual(a["total_absolute_timing_error"], b["total_absolute_timing_error"])
            self.assertEqual(a["worst_policy_terminal_balance"], b["worst_policy_terminal_balance"])
            for key in a["policies"]:
                self.assertEqual(a["policies"][key]["goal_observations"], b["policies"][key]["goal_observations"])

    def test_censored_and_no_qualified(self):
        spec = fixture()
        spec["goals"][1]["occurrence"] = 2
        report = evaluate_design_portfolio(spec)
        self.assertIsNone(report["recommended_id"])
        self.assertIsNone(report["recommended_scenario"])
        self.assertTrue(report["candidate_results"][2]["policies"]["auto"]["goal_observations"][0]["right_censored"])

    def test_repeated_reset_interval_and_baseline_frontier(self):
        spec = {
            "scenario": {"economy": {"currencies": {
                "ore": {"initial": "0", "rate": "1"},
                "core": {"initial": "0", "rate": "0"}}},
                "structure": {"resets": {"r": {"requires": [
                    {"type": "currency_at_least", "id": "ore", "value": "2"}],
                    "reset_currencies": ["ore"], "reward_currency": "core", "reward_amount": "1"}}},
                "duration": "8", "step": "1"},
            "policies": [{"id": "p", "auto_purchase": False, "auto_activate": False,
                          "manual_action_schedule": [], "reset_schedule": [
                              {"id": "r", "time": "3"}, {"id": "r", "time": "8"}]}],
            "goals": [{"policy": "p", "type": "reset_cycle", "id": "r", "occurrence": 2,
                       "target": "5", "tolerance": "0"}], "terminal_currency": "core",
            "candidates": [{"id": "more_reward", "changes": [{"group": "resets", "id": "r",
                "definition": {"requires": [{"type": "currency_at_least", "id": "ore", "value": "2"}],
                               "reset_currencies": ["ore"], "reward_currency": "core",
                               "reward_amount": "2"}}]}]}
        report = evaluate_design_portfolio(spec)
        self.assertEqual(report["recommended_id"], "more_reward")
        self.assertEqual(report["baseline"]["policies"]["p"]["goal_observations"][0]["observed"], Decimal(5))
        self.assertEqual(report["candidate_results"][0]["worst_policy_terminal_balance"], Decimal(4))
        spec["candidates"][0]["changes"][0]["definition"]["requires"][0]["value"] = "4"
        report = evaluate_design_portfolio(spec)
        self.assertEqual(report["recommended_id"], "baseline")
        self.assertEqual(report["candidate_results"][0]["policies"]["p"]["status"],
                         "ineligible_scheduled_reset")
        self.assertIsNone(report["candidate_results"][0]["relative_to_baseline"]["p"])

    def test_invalid_dependency_ablation_is_explicit(self):
        spec = fixture()
        spec["candidates"] = [{"id": "new_chain", "changes": [
            {"group": "layers", "id": "upper", "definition": {"requires": []}},
            {"group": "automations", "id": "auto_miner", "definition": {
                "requires": [{"type": "layer_unlocked", "id": "upper"}],
                "cost": {"ore": "1"}, "operation": "purchase_action",
                "target": "miner", "interval": "1"}}]}]
        report = evaluate_design_portfolio(spec)
        result = report["candidate_results"][0]["ablations"][0]
        self.assertEqual(result["status"], "invalid_counterfactual_dependency")
        self.assertIsNone(result["comparison"])

    def test_new_scheduled_content_is_not_silently_skipped(self):
        spec = fixture()
        spec["candidates"] = [{"id": "new_chain", "changes": [
            {"group": "actions", "id": "new_miner", "definition": {
                "cost": {"ore": "1"}, "max_level": 1, "production": {"ore": "1"}}},
            spec["candidates"][1]["changes"][0]]}]
        spec["policies"][0]["manual_action_schedule"] = [{"time": "2", "id": "new_miner"}]
        spec["goals"][0]["id"] = "new_miner"
        report = evaluate_design_portfolio(spec)
        self.assertEqual(report["baseline"]["policies"]["manual"]["status"],
                         "ineligible_missing_scheduled_content")
        self.assertEqual(report["baseline"]["policies"]["manual"]["missing_scheduled_content"], ["new_miner"])

    def test_rejects_unsupported_fields_and_excess_budget(self):
        spec = fixture()
        spec["candidates"][0]["changes"][0]["definition"]["invented_effect"] = "2"
        with self.assertRaises(ValueError):
            evaluate_design_portfolio(spec)
        spec = fixture()
        spec["scenario"]["duration"] = "100000"
        with self.assertRaisesRegex(ValueError, "resource budget"):
            evaluate_design_portfolio(spec)
        spec = fixture()
        spec["goals"][1]["id"] = "typo"
        with self.assertRaises(ValueError):
            evaluate_design_portfolio(spec)
        spec = fixture()
        spec["candidates"][0]["changes"][0]["definition"] = spec["scenario"]["economy"]["currencies"]["ore"]
        with self.assertRaisesRegex(ValueError, "No-op"):
            evaluate_design_portfolio(spec)

    def test_budget_exhaustion_not_qualified(self):
        spec = fixture()
        spec["max_evaluations_per_run"] = 1
        report = evaluate_design_portfolio(spec)
        self.assertIsNone(report["recommended_id"])
        self.assertEqual(report["baseline"]["policies"]["manual"]["status"], "budget_exhausted")
        self.assertIsNone(report["baseline"]["policies"]["manual"]["terminal_balance"])


if __name__ == "__main__":
    unittest.main()
