"""Test growth-segment scope and comparison invariants without changing source data."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "growth-models" / "segment-registry.json"
COMPARISONS = ROOT / "growth-models" / "policy-comparisons.json"
MODULE = ROOT / "growth-models" / "compare_policies.py"
spec = importlib.util.spec_from_file_location("growth_compare", MODULE)
growth_compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(growth_compare)


class GrowthSegmentRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.comparisons = json.loads(COMPARISONS.read_text(encoding="utf-8"))

    def test_all_six_games_have_conservative_partial_policy_segments(self):
        source = self.registry
        self.assertEqual({s["game_id"] for s in source["segments"]},
                         {"ce", "tpt", "dd", "shark", "imr", "ad"})
        self.assertEqual(source["counts"]["segments"], 14)
        self.assertEqual(source["counts"]["policy_variants"], 72)
        self.assertEqual(source["counts"]["observed_goals"], 52)
        self.assertEqual(source["model_assertions"]["normal_play_verified"], 0)
        self.assertEqual(source["model_assertions"]["automatic_balance_ready"], 0)
        for segment in source["segments"]:
            with self.subTest(segment=segment["segment_id"]):
                self.assertEqual(segment["model_level"], "M2")
                self.assertFalse(segment["independent_reference_crosscheck"])
                self.assertTrue(segment["omitted_systems"])
                self.assertIn(segment["start_state_provenance"],
                              {"injected", "game_initialization"})
                self.assertGreaterEqual(len(segment["policies"]), 2)
                for artifact in segment["source_artifacts"]:
                    self.assertTrue((ROOT / artifact).is_file())
                for row in segment["policies"]:
                    time = row["time_to_event"]
                    self.assertEqual(time["unit"], "game_seconds")
                    self.assertFalse(time["not_applicable"])
                    if time["metric_value"] is None:
                        self.assertIsNotNone(time["missing_reason"])
                    else:
                        self.assertIsNone(time["missing_reason"])
                        self.assertLessEqual(time["metric_value"],
                                             row["observation_horizon_seconds"])

    def test_shark_s1_crossover_n_a_and_not_reached_are_different(self):
        segment = next(s for s in self.registry["segments"] if s["segment_id"] == "shark-s1-investment-42s")
        rows = {p["policy_id"]: p for p in segment["policies"]}
        self.assertTrue(rows["level-only"]["fish_balance_crossover_against_level_only"]["not_applicable"])
        self.assertIsNone(rows["level-and-s1"]["fish_balance_crossover_against_level_only"]["metric_value"])
        self.assertEqual(rows["level-and-s1"]["fish_balance_crossover_against_level_only"]["missing_reason"], "not_observed_within_42_seconds")
        self.assertAlmostEqual(rows["level-and-one-s1"]["fish_balance_crossover_against_level_only"]["metric_value"], 25.933333333333334)

    def test_native_tpt_and_imr_growth_goals_are_appropriately_scoped(self):
        by = {s["segment_id"]: s for s in self.registry["segments"]}
        tpt = {p["policy_id"]: p for p in by["tpt-first-p11-two-prestige-25s"]["policies"]}
        imr = {p["policy_id"]: p for p in by["imr-muscler-level3-90s"]["policies"]}
        self.assertEqual(tpt["first0_buy0"]["time_to_event"]["metric_value"], 10)
        self.assertEqual(tpt["first0_buy5"]["time_to_event"]["metric_value"], 15)
        self.assertIsNone(tpt["first0_no_buy"]["time_to_event"]["metric_value"])
        self.assertAlmostEqual(imr["rank-three-muscler"]["time_to_event"]["metric_value"], 30.1)
        self.assertAlmostEqual(imr["rank-delayed10-three"]["time_to_event"]["metric_value"], 35.05)
        self.assertIsNone(imr["rank-only"]["time_to_event"]["metric_value"])

    def test_dd_fire_investment_stage3_nonreach_and_early_goal(self):
        by = {s["segment_id"]: s for s in self.registry["segments"]}
        dd = by["dd-post-adult-fire2-4-5-14400s"]
        self.assertEqual(dd["start_state_provenance"], "injected")
        self.assertFalse(dd["independent_reference_crosscheck"])
        self.assertEqual(len(dd["policies"]), 14)
        self.assertEqual(sum(p["time_to_event"]["metric_value"] is not None for p in dd["policies"]), 10)
        rows = {p["policy_id"]: p for p in dd["policies"]}
        self.assertEqual(rows["fire1-true-2-4-5"]["time_to_event"]["metric_value"], 35.5)
        self.assertEqual(rows["fire1-false-2-4"]["time_to_event"]["metric_value"], 116)
        for p in dd["policies"]:
            self.assertIsNone(p["milestones"]["dragon_stage3"]["metric_value"])
            self.assertEqual(p["final_state"]["dragonStage"], 2)

    def test_shark_native_120s_level5_and_no_prestige_are_bounded(self):
        segment = next(s for s in self.registry["segments"]
                       if s["segment_id"] == "shark-investment-prestige-120s")
        self.assertEqual(segment["start_state_provenance"], "game_initialization")
        self.assertEqual(segment["model_level"], "M2")
        self.assertFalse(segment["independent_reference_crosscheck"])
        rows = {p["policy_id"]: p for p in segment["policies"]}
        self.assertEqual(len(rows), 4)
        for name in ("level-only", "s1-once"):
            self.assertIsNone(rows[name]["time_to_event"]["metric_value"])
        self.assertAlmostEqual(rows["s1-repeat"]["time_to_event"]["metric_value"], 93.46666666666667)
        self.assertEqual(rows["s1-repeat-reset-first"]["time_to_event"],
                         rows["s1-repeat"]["time_to_event"])
        for row in rows.values():
            self.assertIsNone(row["milestones"]["first_prestige"]["metric_value"])
            self.assertIsNone(row["milestones"]["prestige_available"]["metric_value"])
            self.assertEqual(row["actions"]["prestige_resets"], 0)
        self.assertEqual(rows["s1-repeat"]["actions"]["s1_purchases"], 61)

    def test_shark_first_s2_320s_stop_s1_policy_goal(self):
        segment = next(s for s in self.registry["segments"]
                       if s["segment_id"] == "shark-first-s2-reserve-320s")
        self.assertEqual(segment["model_level"], "M2")
        self.assertEqual(segment["start_state_provenance"], "game_initialization")
        self.assertIn("10Hz", segment["scheduler"])
        self.assertFalse(segment["independent_reference_crosscheck"])
        rows = {p["policy_id"]: p for p in segment["policies"]}
        self.assertEqual(len(rows), 3)
        self.assertIsNone(rows["s1-forever"]["time_to_event"]["metric_value"])
        self.assertEqual(rows["s1-stop120-s2once"]["time_to_event"]["metric_value"], 188.2)
        self.assertEqual(rows["s1-stop240-s2once"]["time_to_event"]["metric_value"], 284.2)
        self.assertEqual(rows["s1-stop120-s2once"]["milestones"]["shark_level_7"]["metric_value"], 170.2)
        self.assertEqual(rows["s1-stop240-s2once"]["milestones"]["shark_level_7"]["metric_value"], 270.7)
        for row in rows.values():
            self.assertIsNone(row["milestones"]["prestige_available"]["metric_value"])
            self.assertEqual(row["observation_horizon_seconds"], 320)

    def test_ce_cpu_and_base_paired_goal_and_incomplete_policies(self):
        segment = next(s for s in self.registry["segments"] if s["segment_id"] == "ce-cpu-base-reserve-240s")
        self.assertEqual(segment["start_state_provenance"], "game_initialization")
        self.assertEqual(segment["model_level"], "M2")
        self.assertFalse(segment["independent_reference_crosscheck"])
        rows = {p["policy_id"]: p for p in segment["policies"]}
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows["cpu-first"]["time_to_event"]["metric_value"], 136.983)
        self.assertEqual(rows["base-first"]["time_to_event"]["metric_value"], 144.111)
        for name in ("cpu-only", "base-only", "no-buy"):
            self.assertIsNone(rows[name]["time_to_event"]["metric_value"])
            self.assertIsNotNone(rows[name]["time_to_event"]["missing_reason"])

    def test_comparison_snapshot_matches_explicit_within_segment_calculation(self):
        self.assertEqual(growth_compare.build(self.registry), self.comparisons)
        self.assertEqual(self.comparisons["summary"], {
            "within_segment_pairs": 34, "both_reached": 22, "unreached_pair_count": 12})
        self.assertFalse(self.comparisons["automatic_balance_ready"])
        self.assertFalse(self.comparisons["normal_play_verified"])
        for x in self.comparisons["comparisons"]:
            with self.subTest(comparison=x["comparison_id"]):
                self.assertFalse(x["independent_reference_crosscheck"])
                self.assertFalse(x["automatic_balance_ready"])
                self.assertEqual(x["model_level"], "M2")
                if x["both_observed"]:
                    self.assertIsNone(x["missing_reason"])
                    self.assertAlmostEqual(x["delta_seconds"],
                                           x["baseline_seconds"] - x["candidate_seconds"],
                                           places=8)
                else:
                    self.assertIsNone(x["delta_seconds"])
                    self.assertIsNone(x["improvement_fraction"])
                    self.assertIsNotNone(x["missing_reason"])

    def test_regression_key_target_event_outcomes(self):
        by_id = {x["comparison_id"]: x for x in self.comparisons["comparisons"]}
        self.assertEqual(by_id["fire-upgrade1-versus-none-single"]["delta_seconds"], 540)
        self.assertEqual(by_id["single-versus-bulk-before-fire"]["delta_seconds"], 7)
        self.assertEqual(by_id["immediate-vs-delayed"]["delta_seconds"], 5)
        self.assertEqual(by_id["s1-versus-level-only-before-level3"]["delta_seconds"], 0)
        self.assertIsNone(by_id["rank-policy-versus-idle"]["delta_seconds"])
        self.assertIsNone(by_id["cost-plus10pct"]["delta_seconds"])
        self.assertEqual(by_id["dd-fire1off-fire5-short-target-tradeoff"]["delta_seconds"], -31)
        self.assertEqual(by_id["dd-fire1on-fire5-short-target-gain"]["delta_seconds"], 9)
        self.assertIsNone(by_id["dd-fire1on-no-investment-unreached"]["delta_seconds"])
        self.assertEqual(by_id["ce-cpu-first-versus-base-saving-both-bought"]["delta_seconds"], 7.128)
        self.assertIsNone(by_id["ce-no-buy-missing-both"]["delta_seconds"])
        self.assertIsNone(by_id["shark-120s-repeat-vs-once-level5"]["delta_seconds"])
        self.assertEqual(by_id["shark-120s-prestige-toggle-unreached"]["delta_seconds"], 0)
        self.assertEqual(by_id["shark-s2-stop120-vs-stop240"]["delta_seconds"], 96)
        self.assertIsNone(by_id["shark-s2-stop120-vs-always-s1"]["delta_seconds"])


if __name__ == "__main__":
    unittest.main()
