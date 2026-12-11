"""Regression and misuse tests for evidence-bounded source-VM Prestige selector."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("native_prestige_time_selector", ROOT / "growth-models" / "native_prestige_time_selector.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class NativePrestigeSelectorTests(unittest.TestCase):
    def source(self, segment):
        cfg = module.CONFIGS[segment]
        return json.loads((ROOT / cfg["path"]).read_text(encoding="utf-8"))

    def select(self, segment, deadline):
        return module.select(segment, deadline, self.source(segment))

    def test_shark_first_prestige_observed_and_censored(self):
        a = self.select("shark-first-prestige", 3600)
        self.assertEqual(a["ranked_policy_ids"], ["fixed-600"])
        self.assertEqual(a["best_observed_policy_id"], "fixed-600")
        self.assertEqual(a["policy_outcomes"][0]["exclusion_reason"], "not_observed_by_horizon")
        b = self.select("shark-first-prestige", 4000)
        self.assertEqual(b["ranked_policy_ids"], ["fixed-600", "fixed-400"])
        c = self.select("shark-first-prestige", 7200)
        self.assertEqual(c["ranked_policy_ids"], ["fixed-600", "fixed-400", "resume-after-s3-300"])
        self.assertFalse(c["automatic_balance_ready"])
        self.assertFalse(c["cross_game_ranking"])

    def test_tpt_second_prestige_and_unobserved_no_buy(self):
        a = self.select("tpt-second-prestige", 10)
        self.assertEqual(a["ranked_policy_ids"], ["first0_buy0"])
        b = self.select("tpt-second-prestige", 12)
        self.assertEqual(b["ranked_policy_ids"], ["first0_buy0", "first0_buy2"])
        c = self.select("tpt-second-prestige", 25)
        self.assertEqual(c["ranked_policy_ids"], ["first0_buy0", "first0_buy2", "first0_buy5", "first5_buy0"])
        missing = next(x for x in c["policy_outcomes"] if x["policy_id"] == "first0_no_buy")
        self.assertIsNone(missing["time_seconds"])
        self.assertEqual(missing["exclusion_reason"], "not_observed_by_horizon")

    def test_bad_deadlines_and_cross_game_input_rejected(self):
        for n in (-1, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                self.select("shark-first-prestige", n)
        with self.assertRaises(ValueError):
            module.select("tpt-second-prestige", 10, self.source("shark-first-prestige"))

    def test_model_level_or_false_validation_claims_fail_closed(self):
        for segment in module.CONFIGS:
            source = self.source(segment)
            for field, value in (("model_level", "M3"), ("normal_play_verified", True),
                                 ("automatic_balance_ready", True), ("version_id", "unverified")):
                altered = json.loads(json.dumps(source))
                altered[field] = value
                with self.subTest(segment=segment, field=field), self.assertRaises(ValueError):
                    module.select(segment, 500, altered)

    def test_corrupt_policy_event_or_start_provenance_rejected(self):
        shark = self.source("shark-first-prestige")
        shark["results"][0]["actual"]["first"]["prestigeReady"] = 8000
        with self.assertRaises(ValueError):
            module.select("shark-first-prestige", 7200, shark)
        tpt = self.source("tpt-second-prestige")
        tpt["start_state_provenance"] = "injected"
        with self.assertRaises(ValueError):
            module.select("tpt-second-prestige", 25, tpt)


if __name__ == "__main__":
    unittest.main()
