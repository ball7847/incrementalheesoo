"""Read-only evidence lookup and M3 fail-closed controls."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
S=importlib.util.spec_from_file_location("pattern_lookup",ROOT/"growth-models/query_design_patterns.py")
M=importlib.util.module_from_spec(S)
S.loader.exec_module(M)


class PatternLookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"growth-models/design-pattern-evidence.json").read_text(encoding="utf-8"))

    def test_all_six_and_one_game(self):
        self.assertEqual(M.lookup(self.data)["selected_count"],6)
        subset=M.lookup(self.data,game="dd")
        self.assertEqual(subset["selected_count"],1)
        self.assertEqual(subset["patterns"][0]["game_id"],"dd")
        self.assertTrue(subset["patterns"][0]["source_artifacts"])

    def test_exact_pattern_filter(self):
        value=M.lookup(self.data,game="shark",pattern_id="prestige-reward-spend-vs-save")
        self.assertEqual(value["selected_count"],1)
        with self.assertRaises(ValueError):
            M.lookup(self.data,game="dd",pattern_id="prestige-reward-spend-vs-save")

    def test_reject_automatic_balance(self):
        with self.assertRaisesRegex(ValueError,"no patterns certified"):
            M.lookup(self.data,require_automatic_ready=True)

    def test_corrupt_source_evidence_rejected(self):
        x=json.loads(json.dumps(self.data))
        x["patterns"][0]["model_level"]="M3"
        with self.assertRaises(ValueError):M.lookup(x)
        y=json.loads(json.dumps(self.data))
        y["cross_game_raw_currency_ranking_allowed"]=True
        with self.assertRaises(ValueError):M.lookup(y)


if __name__=="__main__":
    unittest.main()
