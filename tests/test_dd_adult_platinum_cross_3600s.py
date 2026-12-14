"""Adult Dragon2 (1955s) into Platinum: native original Chromium 3-policy regression."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDAdultPlatinumCrossPolicyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"fresh-adult-platinum-3600s-summary.json").read_text(encoding="utf8"))
        cls.dragon=json.loads((ROOT/"fresh-dragon2-3600s-summary.json").read_text(encoding="utf8"))

    def test_source_and_limit_contract(self):
        d=self.data
        self.assertEqual(d["source_commit"],self.dragon["source_commit"])
        self.assertEqual(d["source_sha256_files_checked"],22)
        self.assertEqual(d["source_deployment_sha_matches"],20)
        self.assertEqual(d["source_deployment_sha_conflicts"],2)
        self.assertEqual(d["horizon_seconds"],3600)
        self.assertEqual(d["source_native_checkpoint_count"],10800)
        self.assertEqual(d["stored_120s_checkpoint_count"],90)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["normal_human_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])

    def test_exact_dragon2_original_prefix_and_hold(self):
        expected=next(x for x in self.dragon["policies"] if x["policy"]=="fire-dragon2")
        observed={x["policy"]:x for x in self.data["policies"]}
        self.assertEqual(set(observed),{"adult-hold-platinum","adult-passive-upgrade","adult-convert-upgrade"})
        for p in observed.values():
            self.assertEqual(p["firstDragon"],165)
            self.assertEqual(p["fireUnlockedAt"],601)
            self.assertEqual(p["dragon2At"],1955)
            self.assertEqual(p["alchemyAt"],2250)
            self.assertEqual(p["calls"]["dragon2"],1)
            self.assertEqual(p["calls"]["click"],3600)
            self.assertEqual([x["seconds"] for x in p["checkpoints120s"]],list(range(120,3601,120)))
            for x,y in zip(p["checkpoints120s"][:19],expected["checkpoints120s"][:19]):
                self.assertEqual(x["seconds"],y["seconds"])
                for key in ("gold","goldPerSecond","goldPerClick","miners","fire"):
                    self.assertAlmostEqual(float(x[key]),float(y[key]),delta=1e-8*max(1,abs(float(y[key]))))
        no=observed["adult-hold-platinum"]
        self.assertEqual(no["final"]["gold"],expected["final"]["gold"])
        self.assertEqual(no["final"]["goldPerSecond"],expected["final"]["goldPerSecond"])

    def test_passive_upgrade_completes_without_manual_conversion(self):
        rows={x["policy"]:x for x in self.data["policies"]}
        no,passive,convert=rows.values()
        self.assertIsNone(no["firstPlatinumUpgrade1At"])
        self.assertIsNone(no["firstPlatinumConversionAt"])
        self.assertEqual(no["calls"]["platinumUpgrade1"],0)
        self.assertEqual(passive["firstPlatinumUpgrade1At"],2300)
        self.assertIsNone(passive["firstPlatinumConversionAt"])
        self.assertEqual(passive["calls"]["platinumConversions"],0)
        self.assertEqual(passive["calls"]["platinumUpgrade1"],20)
        self.assertEqual(passive["final"]["platinumUpgrade1Bought"],20)
        self.assertEqual(passive["final"]["platinum"],"1400")
        self.assertEqual(convert["firstPlatinumConversionAt"],2820)
        self.assertEqual(convert["calls"]["platinumConversions"],27)
        self.assertEqual(convert["calls"]["platinumUpgrade1"],20)
        self.assertEqual(convert["final"]["gold"],"0")

    def test_no_conversion_better_at_this_endpoint_under_full_upgrade_cap(self):
        rows={x["policy"]:x for x in self.data["policies"]}
        passive,convert=rows["adult-passive-upgrade"],rows["adult-convert-upgrade"]
        self.assertAlmostEqual(float(passive["final"]["goldPerSecond"]),427815.0394794782,delta=1e-6)
        self.assertAlmostEqual(float(convert["final"]["goldPerSecond"]),424875.2084034525,delta=1e-6)
        self.assertGreater(float(passive["final"]["goldPerSecond"]),float(convert["final"]["goldPerSecond"]))
        self.assertGreater(float(passive["final"]["gold"]),float(convert["final"]["gold"]))
        self.assertEqual(passive["final"]["fireUpgradesBought"],["8","8","8","8","8"])


if __name__=="__main__":
    unittest.main()
