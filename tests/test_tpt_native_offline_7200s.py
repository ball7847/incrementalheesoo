"""Original Prestige Tree 2h browser-clock offline unit and native save-load regression."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/tpt"


class TPTNativeOffline7200Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"tpt-offline-7200s-summary.json").read_text(encoding="utf8"))

    def test_pinned_original_scope(self):
        d=self.data
        self.assertEqual(d["original_commit"],"cec9198c8ce9a5c6d107179871cbe84fab92ae0d")
        self.assertEqual(d["source_sha256_files_checked"],14)
        self.assertEqual(d["matching_deployed_sha256"],13)
        self.assertEqual(d["source_deployed_conflicts"],["index.html"])
        self.assertEqual(d["reported_offline_limit_hours"],1)
        self.assertEqual(d["harness_offline_wall_seconds"],7200)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["human_wall_clock_verified"])
        self.assertFalse(d["automatic_balance_ready"])

    def test_native_save_load_and_offline_toggles(self):
        p={x["policy"]:x for x in self.data["policies"]}
        self.assertEqual(set(p),{"offline-enabled","offline-disabled"})
        on,off=p["offline-enabled"],p["offline-disabled"]
        self.assertEqual(on["initial_saved"]["points"],off["initial_saved"]["points"])
        for v in p.values():
            self.assertEqual(v["initial_saved"]["points"],v["restored"]["points"])
            self.assertEqual(v["initial_saved"]["p11"],True)
            self.assertEqual(v["initial_saved"]["saveName"],"save1")
        self.assertTrue(on["restored"]["offlineProd"])
        self.assertFalse(off["restored"]["offlineProd"])
        self.assertEqual(on["restored"]["offTimeRemainSeconds"],7200)
        self.assertIsNone(off["restored"]["offTimeRemainSeconds"])

    def test_original_seconds_vs_milliseconds_cap_and_first_loop(self):
        p={x["policy"]:x for x in self.data["policies"]}
        enabled,disabled=p["offline-enabled"],p["offline-disabled"]
        cap_seconds=enabled["restored"]["originalOfflineLimitHours"]*3600
        self.assertEqual(cap_seconds,3600)
        self.assertGreater(enabled["restored"]["offTimeRemainSeconds"],cap_seconds)
        self.assertEqual(enabled["afterOneLoop"]["offTimeRemainSeconds"],6480)
        self.assertIsNone(disabled["afterOneLoop"]["offTimeRemainSeconds"])
        self.assertAlmostEqual(float(enabled["afterOneLoop"]["points"]),725.05,delta=1e-6)
        self.assertAlmostEqual(float(disabled["afterOneLoop"]["points"]),5.05,delta=1e-6)
        self.assertGreater(float(enabled["afterOneLoop"]["points"]),
                           float(disabled["afterOneLoop"]["points"]))


if __name__=="__main__":
    unittest.main()
