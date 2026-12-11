"""Regressions: source-bounded design index must reject provenance/level promotion and corruption."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "design_pattern_builder", ROOT / "growth-models/build_design_pattern_index.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class DesignPatternIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = {
            k: json.loads((ROOT / path).read_text(encoding="utf-8"))
            for k, path in MODULE.FILES.items()
        }

    def test_six_distinct_grounded_patterns_match_source_files(self):
        index = MODULE.build(self.source)
        self.assertEqual(index["pattern_count"], 6)
        self.assertEqual(len({p["game_id"] for p in index["patterns"]}), 6)
        self.assertEqual(
            index,
            json.loads((ROOT / "growth-models/design-pattern-evidence.json").read_text(encoding="utf-8")))
        self.assertFalse(index["automatic_balance_ready"])
        self.assertFalse(index["cross_game_raw_currency_ranking_allowed"])
        self.assertTrue(all(p["model_level"] in ("M1", "M2") for p in index["patterns"]))

    def test_reject_unsupported_model_promotion(self):
        source = copy.deepcopy(self.source)
        source["imr"]["model_level"] = "M3"
        with self.assertRaises(AssertionError):
            MODULE.build(source)

    def test_reject_claimed_normal_browser_play(self):
        source = copy.deepcopy(self.source)
        source["ce"]["normal_play_verified"] = True
        with self.assertRaises(AssertionError):
            MODULE.build(source)

    def test_reject_invalid_rank_cohort_order(self):
        source = copy.deepcopy(self.source)
        source["imr"]["regimes"][2]["policy"] = "rank-five-muscler"
        with self.assertRaises(AssertionError):
            MODULE.build(source)

    def test_reject_shark_reward_level_mismatch(self):
        source = copy.deepcopy(self.source)
        invested = next(x for x in source["shark"]["results"] if x["policy"] == "spend-first-shard-p1")
        invested["firstReset"]["afterP1"]["level"] = "2"
        with self.assertRaises(AssertionError):
            MODULE.build(source)

    def test_nonfinite_metrics_never_enter_index(self):
        for bad in (float("nan"), float("inf"), "Infinity", "NaN", None, True):
            with self.assertRaises(ValueError):
                MODULE.numeric(bad)


if __name__ == "__main__":
    unittest.main()
