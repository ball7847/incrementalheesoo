"""Provenance and numerical regression for DD 1200s original browser pacing ledger."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dd_pacing", ROOT / "growth-models/dd_native_1200s_pacing_ledger.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class DD1200PacingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads(mod.SOURCE.read_text(encoding="utf8"))
        cls.ref = json.loads(mod.REFERENCE.read_text(encoding="utf8"))
        cls.frozen = json.loads(mod.OUTPUT.read_text(encoding="utf8"))

    def test_frozen_artifact_reproducible(self):
        self.assertEqual(mod.build(self.source, self.ref), self.frozen)
        self.assertFalse(self.frozen["automatic_balance_ready"])
        self.assertFalse(self.frozen["new_original_runtime_executed"])
        self.assertEqual(self.frozen["model_level"], "M2")

    def test_fresh_three_cohorts_and_source_actions(self):
        self.assertEqual([r["policy_id"] for r in self.frozen["ledger"]], list(mod.NAMES))
        self.assertEqual([r["observed_miners_1200"] for r in self.frozen["ledger"]], [1,75,75])
        self.assertEqual([r["first_dragon_seconds"] for r in self.frozen["ledger"]], [120,166,165])
        self.assertTrue(all(r["original_click_calls"] == 1200 for r in self.frozen["ledger"]))

    def test_reinvest_advantage_is_only_at_observed_samples(self):
        points = self.frozen["observed_60s_comparisons"]
        self.assertEqual(len(points), 20)
        self.assertEqual([v["seconds"] for v in points], list(range(60,1201,60)))
        self.assertTrue(all(v["reinvest_more_gold_than_bulk"] for v in points))
        self.assertAlmostEqual(points[-1]["reinvest_minus_bulk_gold"], 462.031427, places=6)

    def test_source_600s_regression_failure(self):
        sample = json.loads(json.dumps(self.ref))
        row = next(p for p in sample["policies"] if p["policy"] == "miner-one")
        row["final"]["gold"] = "2000"
        with self.assertRaises(ValueError):
            mod.build(self.source, sample)

    def test_invalid_nonfinite_source_raises(self):
        for v in ("NaN","Infinity","-1"):
            with self.subTest(v=v), self.assertRaises(ValueError):
                mod.decimal_number(v)
        corrupt = json.loads(json.dumps(self.source))
        corrupt["policies"][0]["checkpoints60s"][0]["gold"] = "Infinity"
        with self.assertRaises(ValueError):
            mod.build(corrupt,self.ref)


if __name__ == "__main__":
    unittest.main()
