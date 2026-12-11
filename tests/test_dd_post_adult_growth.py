"""Regression audit for 14 DD post-adult policies, not normal browser gameplay."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "games/dd/post-adult-fire-investment-samples.json"
REGISTRY = ROOT / "growth-models/segment-registry.json"


class DDPostAdultGrowthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SRC.read_text(encoding="utf-8"))
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.rows = {(s["prior_model_fire1"], s["policy"]): s for s in cls.data["scenarios"]}

    def test_scope_and_reproducible_coverage(self):
        d = self.data
        self.assertEqual(d["scenario_count"], 14)
        self.assertEqual(d["checkpoints"], 1680)
        self.assertEqual(len(self.rows), 14)
        self.assertEqual(d["model_level"], "M2")
        self.assertFalse(d["normal_play_verified"])
        self.assertFalse(d["independent_browser_reference"])
        self.assertEqual(d["constraints"]["continuationSeconds"], 14400)
        self.assertEqual(d["constraints"]["startOriginalElapsedSeconds"], 14400)
        self.assertEqual(len(d["source_sha256"]), 6)
        for row in d["scenarios"]:
            with self.subTest(fire1=row["prior_model_fire1"], policy=row["policy"]):
                self.assertEqual(len(row["checkpoints"]), 120)
                self.assertEqual(row["final"]["seconds_from_4h"], 14400)
                self.assertEqual(row["final"]["dragonStage"], 2)
                self.assertIsNone(row["first"]["dragonStage3"])
                self.assertLess(float(row["final"]["gold"]), 1e12)
                for id_ in ("2", "4", "5"):
                    if int(id_) not in row["priority"]:
                        self.assertEqual(row["purchaseCounts"][id_], 0)

    def test_earlier_gold_goal_can_conflict_with_later_target(self):
        no_fire1_fast = self.rows[False, "2-4"]
        no_fire1_all = self.rows[False, "2-4-5"]
        self.assertEqual(no_fire1_fast["first"]["alchemyGold20m"], 116)
        self.assertEqual(no_fire1_all["first"]["alchemyGold20m"], 147)
        self.assertEqual(no_fire1_fast["first"]["gold1e9"], 5671)
        self.assertEqual(no_fire1_all["first"]["gold1e9"], 2766.5)
        best = self.rows[True, "2-4-5"]
        self.assertEqual(best["first"]["alchemyGold20m"], 35.5)
        self.assertEqual(best["first"]["gold1e9"], 717.5)
        self.assertAlmostEqual(float(best["final"]["gold"]), 60157244670.446785, places=1)
        self.assertEqual(sum(x["first"]["alchemyGold20m"] is not None
                             for x in self.data["scenarios"]), 10)

    def test_buy_order_same_in_these_initial_conditions_only(self):
        for fire1 in (False, True):
            with self.subTest(fire1=fire1):
                a = self.rows[fire1, "2-4-5"]
                b = self.rows[fire1, "5-4-2"]
                self.assertEqual(a["first"], b["first"])
                self.assertEqual(a["final"], b["final"])
                self.assertEqual(a["checkpoints"], b["checkpoints"])

    def test_common_registry_never_raises_model_readiness(self):
        segment = next(x for x in self.registry["segments"]
                       if x["segment_id"] == "dd-post-adult-fire2-4-5-14400s")
        self.assertEqual(segment["model_level"], "M2")
        self.assertEqual(segment["start_state_provenance"], "injected")
        self.assertFalse(segment["independent_reference_crosscheck"])
        self.assertEqual(len(segment["policies"]), 14)
        for row in segment["policies"]:
            self.assertIsNone(row["milestones"]["dragon_stage3"]["metric_value"])


if __name__ == "__main__":
    unittest.main()
