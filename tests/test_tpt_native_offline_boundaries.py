"""Pinned original TPT Vue save/reload clock boundary and seconds-vs-ms cap."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/tpt"


class TPTNativeOfflineBoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sweep=json.loads((ROOT/"tpt-offline-limit-boundaries-summary.json").read_text(encoding="utf8"))
        cls.earlier=json.loads((ROOT/"tpt-offline-7200s-summary.json").read_text(encoding="utf8"))

    def test_source_contract(self):
        d=self.sweep
        self.assertEqual(d["original_commit"],self.earlier["original_commit"])
        self.assertEqual(d["source_sha256_files_checked"],14)
        self.assertEqual(d["matching_deployed_sha256"],13)
        self.assertEqual(d["source_deployed_sha_conflicts"],["index.html"])
        self.assertEqual(d["original_offline_limit_hours"],1)
        self.assertEqual(d["observed_source_cap_seconds"],3600000)
        self.assertEqual(d["policy_count"],6)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["real_wall_time_verified"])

    def test_all_original_boundaries_and_prior_7200_replay(self):
        d={p["policy"]:p for p in self.sweep["policies"]}
        self.assertEqual(set(d),{
            "enabled-1800s","enabled-3600s","enabled-7200s",
            "enabled-3600000s","enabled-3600001s","disabled-7200s",
        })
        prior={p["policy"]:p for p in self.earlier["policies"]}
        for k,ref in (("enabled-7200s","offline-enabled"),
                      ("disabled-7200s","offline-disabled")):
            p=d[k]
            self.assertEqual(p["initial_saved"],prior[ref]["initial_saved"])
            self.assertEqual(p["restored"],prior[ref]["restored"])
            self.assertEqual(p["afterOneLoop"],prior[ref]["afterOneLoop"])

    def test_actual_maximum_is_1000_hours_not_one_hour(self):
        d={p["policy"]:p for p in self.sweep["policies"]}
        for elapsed in (1800,3600,7200,3600000,3600001):
            with self.subTest(elapsed=elapsed):
                p=d[f"enabled-{elapsed}s"]
                self.assertEqual(p["restored"]["offTimeRemainSeconds"],elapsed)
                capped=min(elapsed,3600000)
                self.assertAlmostEqual(p["afterOneLoop"]["offTimeRemainSeconds"],
                                       0.9*capped,delta=1e-6)
                self.assertAlmostEqual(float(p["afterOneLoop"]["points"]),
                                       5.05+0.1*capped,delta=1e-6)
        self.assertEqual(d["enabled-3600000s"]["afterOneLoop"],
                         d["enabled-3600001s"]["afterOneLoop"])
        self.assertGreater(d["enabled-7200s"]["restored"]["offTimeRemainSeconds"],3600)

    def test_disabled_does_not_credit_simulated_absence(self):
        d={p["policy"]:p for p in self.sweep["policies"]}
        p=d["disabled-7200s"]
        self.assertIsNone(p["restored"]["offTimeRemainSeconds"])
        self.assertIsNone(p["afterOneLoop"]["offTimeRemainSeconds"])
        self.assertFalse(p["initial_saved"]["offlineProd"])
        self.assertAlmostEqual(float(p["afterOneLoop"]["points"]),5.05,delta=1e-6)


if __name__=="__main__":
    unittest.main()
