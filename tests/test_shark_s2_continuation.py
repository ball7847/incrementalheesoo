"""Original SHA-bounded Shark first-s2 investment experiments: state and clock constraints."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
P240=ROOT/"games/shark/first-s2-240s-10hz-samples.json"
P320=ROOT/"games/shark/first-s2-reserve-320s-10hz-samples.json"


class SharkS2ContinuationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p240=json.loads(P240.read_text(encoding="utf-8"))
        cls.p320=json.loads(P320.read_text(encoding="utf-8"))

    def test_coarse_240s_is_native_partial_not_browser_reference(self):
        d=self.p240
        self.assertEqual(d["scheduler"]["fps"],10)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["normal_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])
        rows={p["policy"]:p for p in d["policies"]}
        self.assertEqual(set(rows),{"repeat-s1-only","repeat-s1-first-s2"})
        for r in rows.values():
            self.assertEqual(r["first"]["level5"],92.8)
            self.assertIsNone(r["first"]["level7"])
            self.assertIsNone(r["first"]["s2"])
            self.assertEqual(r["actions"]["s2"],0)
            self.assertEqual(r["final"]["sharkLevel"],"6")
            self.assertEqual(r["final"]["s1"],"82")
        self.assertEqual(rows["repeat-s1-only"]["final"],rows["repeat-s1-first-s2"]["final"])

    def test_10hz_calibration_is_explicitly_not_an_independent_reference(self):
        p=self.p240["calibration"]
        self.assertEqual((p["referenceFps"],p["experimentalFps"]),(30,10))
        self.assertEqual((p["referenceLevel"],p["coarseLevel"]),("5","5"))
        self.assertNotEqual(p["referenceFish"],p["coarseFish"])

    def test_320s_reserve_is_same_original_10hz_and_preserves_prefix(self):
        rows={p["policy"]:p for p in self.p320["policies"]}
        self.assertEqual(set(rows),{"s1-forever","s1-stop120-s2once","s1-stop240-s2once"})
        self.assertEqual(self.p320["scheduler"]["Hz"],10)
        self.assertEqual(self.p320["model_level"],"M2")
        self.assertFalse(self.p320["normal_play_verified"])
        baseline=self.p240["policies"][0]["checkpoints"]
        old240=next(x for x in baseline if x["seconds"]==240)
        for name in ("s1-forever","s1-stop240-s2once"):
            current240=next(x for x in rows[name]["checkpoints"] if x["seconds"]==240)
            self.assertEqual(current240,old240)
        for p in rows.values():
            self.assertEqual(len(p["checkpoints"]),33)
            self.assertEqual(p["final"]["seconds"],320)
            self.assertGreaterEqual(p["actions"]["s2Buys"],0)
            self.assertLessEqual(p["actions"]["s2Buys"],1)
            if p["first"]["s2"] is not None:
                self.assertIsNotNone(p["first"]["level7"])
                self.assertGreaterEqual(p["first"]["s2"],p["first"]["level7"])
                self.assertEqual(p["actions"]["s2Buys"],1)
            else:
                self.assertEqual(p["actions"]["s2Buys"],0)

if __name__=="__main__":
    unittest.main()
