"""Original Calculator Evolution 899.91s two-Program policy native Chromium regression."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/ce"


class CEOriginal900sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new=json.loads((ROOT/"original-program-900s-summary.json").read_text(encoding="utf8"))
        cls.old=json.loads((ROOT/"original-program-300s-summary.json").read_text(encoding="utf8"))

    def test_pinned_source_contract(self):
        d=self.new
        self.assertEqual(d["version_id"],self.old["version_id"])
        self.assertEqual(d["source_sha256_files_checked"],13)
        self.assertEqual(d["horizon_ticks_per_policy"],27270)
        self.assertEqual(d["horizon_game_seconds"],899.91)
        self.assertEqual(d["checkpoint_count_per_policy"],909)
        self.assertEqual(d["policy_count"],2)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["normal_human_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])

    def test_both_original_300s_prefix_milestones(self):
        old={p["policy"]:p for p in self.old["policies"]}
        policies={p["policy"]:p for p in self.new["policies"]}
        self.assertEqual(set(policies),{"alternate-inc-mine","rotate-inc-memory-mine"})
        for p in policies.values():
            previous=old[p["policy"]]
            self.assertEqual(p["firstMoneyPositive"],previous["firstMoneyPositive"])
            self.assertEqual(p["firstDigitTwo"],previous["firstDigitTwo"])
            self.assertEqual(p["eventCount"],909)
            self.assertEqual(p["final"]["seconds"],899.91)
            self.assertEqual(p["final"]["firstCpuUpgrade"],0)
            self.assertEqual(p["final"]["firstBaseUpgrade"],0)
            self.assertEqual(p["final"]["cpuHz"],"1")

    def test_original_terminal_900s_difference(self):
        rows={p["policy"]:p for p in self.new["policies"]}
        a=rows["alternate-inc-mine"]["final"]
        b=rows["rotate-inc-memory-mine"]["final"]
        self.assertEqual(a["number"],"1")
        self.assertEqual(b["number"],"63")
        self.assertEqual(a["digits"],"1")
        self.assertEqual(b["digits"],"6")
        self.assertEqual(a["base"],"2")
        self.assertEqual(b["base"],"2")
        self.assertAlmostEqual(float(a["money"]),0.01498167,delta=1e-10)
        self.assertAlmostEqual(float(b["money"]),0.45719289,delta=1e-10)
        self.assertAlmostEqual(float(a["moneyPerSecond"]),1/30000,delta=1e-12)
        self.assertAlmostEqual(float(b["moneyPerSecond"]),0.0021,delta=1e-12)
        self.assertGreater(float(b["money"]),float(a["money"]))


if __name__=="__main__":
    unittest.main()
