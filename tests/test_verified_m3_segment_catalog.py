"""Regression checks for independently source referenced, scoped E4/M3 segments."""
import json
import unittest
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "growth-models" / "verified_m3_catalog.py"
SPEC = importlib.util.spec_from_file_location("verified_m3_catalog", CODE)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class VerifiedM3SegmentIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = mod.make_index()
        cls.frozen = json.loads((ROOT / "growth-models" / "verified-m3-segments.json").read_text("utf-8"))

    def test_recompute_matches_frozen(self):
        self.assertEqual(self.catalog, self.frozen)

    def test_only_two_scoped_original_browser_segments(self):
        self.assertEqual(self.catalog["certified_segments"], 2)
        self.assertEqual(set(self.catalog["games_with_scoped_m3"]), {"shark", "tpt"})
        self.assertEqual({x["game_id"] for x in self.catalog["segments"]}, {"shark", "tpt"})

    def test_scoped_only_never_automatic_balance(self):
        self.assertIs(self.catalog["automatic_balance_ready"], False)
        self.assertIs(self.catalog["cross_game_raw_currency_ranking_allowed"], False)
        for x in self.catalog["segments"]:
            self.assertEqual((x["evidence_level"], x["model_level"]), ("E4", "M3"))
            self.assertIs(x["automatic_balance_ready"], False)
            self.assertTrue(x["unverified"])
            self.assertTrue((ROOT / x["source_evidence"]).is_file())

    def test_censored_baselines_remain_null(self):
        for x in self.catalog["segments"]:
            self.assertIsNone(x["baseline"]["time_seconds"])
            self.assertGreater(x["baseline"]["horizon_seconds"], 0)
            self.assertIn("not_observed", x["baseline"]["reason"])
        self.assertEqual(self.catalog["segments"][0]["goal"]["time_seconds"], 188.2)
        self.assertEqual(self.catalog["segments"][1]["goal"]["time_seconds"], 10.05)

    def test_tpt_deployed_html_mismatch_must_be_disclosed(self):
        tpt = next(x for x in self.catalog["segments"] if x["game_id"] == "tpt")
        self.assertIn("index.html differs", tpt["coverage"])
        self.assertIn("public deployed index.html exact equivalence", tpt["unverified"])


if __name__ == "__main__":
    unittest.main()
