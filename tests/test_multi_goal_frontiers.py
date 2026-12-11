"""Regression and counterexamples for strictly scoped two-goal frontiers."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("frontier", ROOT / "growth-models" / "multi_goal_frontiers.py")
frontier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontier)


class MultiGoalFrontierTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "growth-models" / "segment-registry.json").read_text(encoding="utf-8"))
        cls.snapshot = json.loads((ROOT / "growth-models" / "multi-goal-frontiers.json").read_text(encoding="utf-8"))

    def test_frozen_report_is_reproducible(self):
        self.assertEqual(frontier.build(self.registry), self.snapshot)
        self.assertFalse(self.snapshot["normal_play_verified"])
        self.assertFalse(self.snapshot["automatic_balance_ready"])
        self.assertEqual(self.snapshot["summary"]["cohorts"], 3)
        self.assertEqual(self.snapshot["summary"]["policies"], 19)

    def test_ce_has_two_non_dominating_purchasing_orders(self):
        cohort = next(g for g in self.snapshot["cohorts"] if g["game_id"] == "ce")
        rows = {p["policy_id"]: p for p in cohort["policies"]}
        self.assertEqual(rows["cpu-first"]["times_seconds"], {"first_cpu": 129.822, "first_base": 136.983})
        self.assertEqual(rows["base-first"]["times_seconds"], {"first_cpu": 144.111, "first_base": 134.574})
        self.assertEqual(rows["cpu-first"]["frontier_status"], "nondominated_observed")
        self.assertEqual(rows["base-first"]["frontier_status"], "nondominated_observed")
        for name in ("cpu-only", "base-only", "no-buy"):
            self.assertEqual(rows[name]["frontier_status"], "unassessable_missing_goal")
            self.assertEqual(rows[name]["dominated_by"], [])

    def test_dd_cohorts_never_mix_injected_fire1_states(self):
        groups = [g for g in self.snapshot["cohorts"] if g["game_id"] == "dd"]
        self.assertEqual({g["cohort"] for g in groups}, {"fire1-false", "fire1-true"})
        for g in groups:
            self.assertTrue(all(p["policy_id"].startswith(g["cohort"]) for p in g["policies"]))
        false = next(g for g in groups if g["cohort"] == "fire1-false")
        f = {p["policy_id"]: p for p in false["policies"]}
        self.assertEqual(f["fire1-false-2-4"]["frontier_status"], "nondominated_observed")
        self.assertEqual(f["fire1-false-2-4-5"]["frontier_status"], "nondominated_observed")
        self.assertEqual(f["fire1-false-5-4-2"]["frontier_status"], "nondominated_observed")
        self.assertEqual(f["fire1-false-fire4"]["frontier_status"], "unassessable_missing_goal")
        true = next(g for g in groups if g["cohort"] == "fire1-true")
        t = {p["policy_id"]: p for p in true["policies"]}
        self.assertEqual(t["fire1-true-2-4"]["frontier_status"], "dominated")
        self.assertIn("fire1-true-2-4-5", t["fire1-true-2-4"]["dominated_by"])
        self.assertEqual(t["fire1-true-2-4-5"]["frontier_status"], "nondominated_observed")
        self.assertEqual(t["fire1-true-5-4-2"]["frontier_status"], "nondominated_observed")

    def test_censored_missing_milestone_is_never_treated_as_infinity(self):
        copy = json.loads(json.dumps(self.registry))
        ce = next(s for s in copy["segments"] if s["segment_id"] == "ce-cpu-base-reserve-240s")
        ce["policies"][0]["milestones"]["first_base"]["metric_value"] = None
        rebuilt = frontier.build(copy)
        rows = {p["policy_id"]: p for g in rebuilt["cohorts"] if g["game_id"] == "ce" for p in g["policies"]}
        self.assertEqual(rows["cpu-first"]["frontier_status"], "unassessable_missing_goal")
        self.assertNotIn("cpu-first", rows["base-first"]["dominated_by"])


if __name__ == "__main__":
    unittest.main()
