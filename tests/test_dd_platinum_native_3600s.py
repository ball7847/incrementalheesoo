"""Source-native DodecaDragons Alchemy to passive Platinum, conversion and upgrades."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDPlatinum3600sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"fresh-platinum-3600s-summary.json").read_text(encoding="utf8"))
        cls.earlier=json.loads((ROOT/"fresh-fire-alchemy-3600s-summary.json").read_text(encoding="utf8"))

    def test_evidence_and_common_source(self):
        x=self.data
        self.assertEqual(x["source_commit"],self.earlier["source_commit"])
        self.assertEqual(x["source_git_files_checked"],22)
        self.assertEqual(x["source_matching_deployed_sha256"],20)
        self.assertEqual(x["source_deployed_sha_conflicts"],2)
        self.assertEqual(x["horizon_seconds"],3600)
        self.assertEqual(x["source_native_checkpoint_count"],10800)
        self.assertEqual(x["stored_120s_checkpoint_count"],90)
        self.assertEqual(x["model_level"],"M2")
        self.assertFalse(x["normal_human_play_verified"])
        self.assertFalse(x["automatic_balance_ready"])

    def test_exact_prior_native_fire_alchemy_prefix(self):
        ref=next(p for p in self.earlier["policies"] if p["policy"]=="fire-upgrades")
        for p in self.data["policies"]:
            self.assertEqual(p["alchemyAt"],ref["alchemyAt"])
            self.assertEqual(p["fireUnlockedAt"],ref["fireUnlockedAt"])
            self.assertEqual([a["seconds"] for a in p["checkpoints120s"]],list(range(120,3601,120)))
            for a,b in zip(p["checkpoints120s"][:23],ref["checkpoints120s"][:23]):
                self.assertEqual(a["seconds"],b["seconds"])
                for key in ("gold","goldPerSecond","goldPerClick","miners","fire"):
                    self.assertAlmostEqual(float(a[key]),float(b[key]),delta=1e-8*max(1,abs(float(b[key]))))

    def test_first_platinum_upgrade_precedes_first_manual_conversion(self):
        rows={p["policy"]:p for p in self.data["policies"]}
        self.assertEqual(set(rows),{"no-platinum-convert","passive-platinum-upgrade","convert-platinum-every30"})
        a,p,b=rows["no-platinum-convert"],rows["passive-platinum-upgrade"],rows["convert-platinum-every30"]
        self.assertIsNone(a["firstPlatinumConversionAt"])
        self.assertIsNone(a["firstPlatinumUpgrade1At"])
        self.assertEqual(a["calls"]["platinumConversions"],0)
        self.assertEqual(a["calls"]["platinumUpgrade1"],0)
        self.assertEqual(a["final"]["platinum"],"3524")
        self.assertIsNone(p["firstPlatinumConversionAt"])
        self.assertEqual(p["calls"]["platinumConversions"],0)
        self.assertIsNotNone(p["firstPlatinumUpgrade1At"])
        self.assertGreater(p["calls"]["platinumUpgrade1"],0)
        self.assertGreater(float(p["final"]["goldPerSecond"]),float(a["final"]["goldPerSecond"]))
        self.assertEqual(p["firstPlatinumUpgrade1At"],2769)
        self.assertEqual(p["calls"]["platinumUpgrade1"],17)
        self.assertEqual(p["final"]["platinumUpgrade1Bought"],17)
        self.assertEqual(p["final"]["platinum"],"124")
        self.assertAlmostEqual(float(p["final"]["goldPerSecond"]),212507.91966046835,delta=1e-6)
        self.assertGreater(float(p["final"]["gold"]),float(a["final"]["gold"]))
        self.assertEqual(b["firstPlatinumUpgrade1At"],2769)
        self.assertEqual(b["firstPlatinumConversionAt"],2820)
        self.assertLess(b["firstPlatinumUpgrade1At"],b["firstPlatinumConversionAt"])
        self.assertEqual(b["calls"]["platinumConversions"],27)
        self.assertEqual(b["calls"]["platinumUpgrade1"],20)
        self.assertEqual(b["final"]["platinumUpgrade1Bought"],20)
        self.assertEqual(b["final"]["platinum"],"104")
        self.assertGreater(float(b["final"]["goldPerSecond"]),float(p["final"]["goldPerSecond"]))
        self.assertEqual(b["final"]["gold"],"0")
        self.assertEqual(b["final"]["platinumConvertCooldown"],3)
        self.assertEqual(b["final"]["fireUpgradesBought"],["8","8","8","8","6"])

    def test_control_matches_original_3600s_no_conversion(self):
        origin=next(p for p in self.earlier["policies"] if p["policy"]=="fire-upgrades")
        control=next(p for p in self.data["policies"] if p["policy"]=="no-platinum-convert")
        for k in ("gold","goldPerSecond","goldPerClick","miners","fire"):
            self.assertAlmostEqual(float(control["final"][k]),float(origin["final"][k]),
                                   delta=1e-8*max(1,abs(float(origin["final"][k]))))


if __name__=="__main__":
    unittest.main()
