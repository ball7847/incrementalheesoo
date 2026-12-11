"""Regression tests of the observed-policy target selector, including unsafe cases."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
module = ROOT / "growth-models" / "goal_policy_selector.py"
spec = importlib.util.spec_from_file_location("target_selector", module)
selector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selector)


class GoalPolicySelectorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "growth-models" / "segment-registry.json").read_text(encoding="utf-8"))
        cls.frontiers = json.loads((ROOT / "growth-models" / "multi-goal-frontiers.json").read_text(encoding="utf-8"))

    def choose(self, segment, goals, **opts):
        return selector.select(self.registry, self.frontiers, segment, goals, **opts)

    def test_ce_first_cpu_priority_and_base_tradeoff(self):
        seg = "ce-cpu-base-reserve-240s"
        r = self.choose(seg, {"first_cpu": 135, "first_base": 140})
        self.assertEqual(r["ranked_feasible_policy_ids"], ["cpu-first"])
        self.assertEqual(r["best_observed_policy_id"], "cpu-first")
        self.assertFalse(r["normal_play_verified"])
        self.assertFalse(r["automatic_balance_ready"])
        r2 = self.choose(seg, {"first_base": 135, "first_cpu": 150})
        self.assertEqual(r2["ranked_feasible_policy_ids"], ["base-first"])
        # Priority order changes the observed winner when both satisfy deadlines.
        r3 = self.choose(seg, {"first_cpu": 150, "first_base": 150})
        self.assertEqual(r3["best_observed_policy_id"], "cpu-first")
        r4 = self.choose(seg, {"first_base": 150, "first_cpu": 150})
        self.assertEqual(r4["best_observed_policy_id"], "base-first")

    def test_missing_ce_goal_is_not_a_zero_or_a_loss(self):
        r = self.choose("ce-cpu-base-reserve-240s", {"first_cpu": 240, "first_base": 240})
        cpu_only = next(p for p in r["policy_outcomes"] if p["policy_id"] == "cpu-only")
        self.assertIsNone(cpu_only["observed_times_seconds"]["first_base"])
        self.assertIn("first_base:not_observed_within_horizon", cpu_only["reasons"])
        self.assertNotIn("cpu-only", r["ranked_feasible_policy_ids"])

    def test_dd_requires_explicit_stratum_and_no_cross_state_ranking(self):
        seg = "dd-post-adult-fire2-4-5-14400s"
        with self.assertRaisesRegex(ValueError, "cohort"):
            self.choose(seg, {"gold_20m": 200})
        a = self.choose(seg, {"gold_20m": 120, "gold_1e9": 6000}, cohort="fire1-false")
        self.assertEqual(a["ranked_feasible_policy_ids"], ["fire1-false-2-4"])
        b = self.choose(seg, {"gold_1e9": 3000, "gold_20m": 150}, cohort="fire1-false")
        self.assertEqual(b["ranked_feasible_policy_ids"],
                         ["fire1-false-2-4-5", "fire1-false-5-4-2"])
        c = self.choose(seg, {"gold_20m": 50, "gold_1e9": 800}, cohort="fire1-true")
        self.assertEqual(c["best_observed_policy_id"], "fire1-true-2-4-5")
        self.assertTrue(all(x.startswith("fire1-true")
                            for x in c["ranked_feasible_policy_ids"]))

    def test_shark_level5_and_censored_prestige(self):
        seg = "shark-investment-prestige-120s"
        r = self.choose(seg, {"shark_level_5": 100})
        self.assertEqual(r["ranked_feasible_policy_ids"],
                         ["s1-repeat", "s1-repeat-reset-first"])
        for p in r["policy_outcomes"]:
            if p["policy_id"] == "s1-once":
                self.assertIsNone(p["observed_times_seconds"]["shark_level_5"])
        r = self.choose(seg, {"prestige_available": 120})
        self.assertEqual(r["ranked_feasible_policy_ids"], [])
        self.assertIsNone(r["best_observed_policy_id"])
        self.assertTrue(all("prestige_available:not_observed_within_horizon" in p["reasons"]
                            for p in r["policy_outcomes"]))

    def test_new_original_shark_s2_deadline_selector(self):
        seg = "shark-first-s2-reserve-320s"
        early = self.choose(seg, {"first_s2": 200, "shark_level_7": 180})
        self.assertEqual(early["ranked_feasible_policy_ids"], ["s1-stop120-s2once"])
        self.assertEqual(early["best_observed_policy_id"], "s1-stop120-s2once")
        broad = self.choose(seg, {"first_s2": 300})
        self.assertEqual(broad["ranked_feasible_policy_ids"],
                         ["s1-stop120-s2once", "s1-stop240-s2once"])
        self.assertEqual(broad["best_observed_policy_id"], "s1-stop120-s2once")
        no_prestige = self.choose(seg, {"prestige_available": 320})
        self.assertIsNone(no_prestige["best_observed_policy_id"])
        self.assertEqual(no_prestige["ranked_feasible_policy_ids"], [])
        unknown = next(p for p in early["policy_outcomes"] if p["policy_id"] == "s1-forever")
        self.assertIsNone(unknown["observed_times_seconds"]["first_s2"])
        self.assertIn("first_s2:not_observed_within_horizon", unknown["reasons"])

    def test_scripted_action_budget_is_not_human_workload(self):
        seg = "shark-investment-prestige-120s"
        limited = self.choose(seg, {"shark_level_5": 100}, action_cap=65)
        self.assertEqual(limited["ranked_feasible_policy_ids"], [])
        enough = self.choose(seg, {"shark_level_5": 100}, action_cap=66)
        self.assertEqual(len(enough["ranked_feasible_policy_ids"]), 2)
        unknown = self.choose("ce-cpu-base-reserve-240s",
                              {"first_cpu": 200}, action_cap=100)
        self.assertEqual(unknown["ranked_feasible_policy_ids"], [])
        self.assertTrue(all("action_count_unavailable" in p["reasons"]
                            for p in unknown["policy_outcomes"]))

    def test_invalid_deadlines_goals_and_cohorts_rejected(self):
        seg = "ce-cpu-base-reserve-240s"
        for value in (float("nan"), float("inf"), -1, True):
            with self.subTest(value=str(value)), self.assertRaises(ValueError):
                self.choose(seg, {"first_cpu": value})
        with self.assertRaisesRegex(ValueError, "approved milestone"):
            self.choose(seg, {"prestige": 240})
        with self.assertRaisesRegex(ValueError, "unknown cohort"):
            self.choose(seg, {"first_cpu": 240}, cohort="fire1-false")
        with self.assertRaisesRegex(ValueError, "unsupported segment"):
            self.choose("ad-second-dimension-300s", {"first_second_tier_purchase": 45})
        with self.assertRaises(ValueError):
            self.choose(seg, {"first_cpu": 200}, action_cap=-2)

    def test_cohort_corruption_rejected(self):
        altered = json.loads(json.dumps(self.frontiers))
        altered["cohorts"][0]["policies"] = altered["cohorts"][0]["policies"][:1]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            selector.select(self.registry, altered,
                            "ce-cpu-base-reserve-240s", {"first_cpu": 150})


if __name__ == "__main__":
    unittest.main()
