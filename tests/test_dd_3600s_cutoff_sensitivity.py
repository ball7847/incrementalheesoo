"""Fresh official DD 3600s investment-cutoff policies and earlier source reference."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]/"games/dd"


class DDCutoffSensitivityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):return json.loads((ROOT/name).read_text(encoding="utf8"))
        cls.data=read("fresh-cutoff-sweep-3600s-summary.json")
        cls.ref600=read("fresh-miner-dragon-600s-summary.json")
        cls.ref1200=read("fresh-miner-dragon-1200s-summary.json")

    def test_pinned_source_and_horizon(self):
        d=self.data
        self.assertEqual(d["source_commit"],self.ref600["source_commit"])
        self.assertEqual(d["source_commit"],self.ref1200["source_commit"])
        self.assertEqual(d["source_git_files_checked"],22)
        self.assertEqual(d["matching_deployed_sha256"],20)
        self.assertEqual(d["source_deployment_conflicts"],2)
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["normal_human_play_verified"])
        self.assertEqual(d["model_level"],"M2")
        self.assertEqual(d["horizon_seconds"],3600)
        self.assertEqual(d["full_checkpoint_count"],10800)
        self.assertEqual(d["stored_120s_checkpoint_count"],90)

    def test_reference_600_and_1200(self):
        d=self.data
        first=next(p for p in self.ref600["policies"] if p["policy"]=="miner-reinvest")
        second=next(p for p in self.ref1200["policies"] if p["policy"]=="miner-reinvest")
        self.assertEqual({p["policy"] for p in d["policies"]},{"cutoff600","cutoff1800","cutoff2400"})
        for p in d["policies"]:
            with self.subTest(policy=p["policy"]):
                self.assertEqual(len(p["checkpoints120s"]),30)
                self.assertEqual([v["seconds"] for v in p["checkpoints120s"]],list(range(120,3601,120)))
                self.assertEqual(p["checkpoint_count"],3600)
                self.assertEqual(p["final"],p["checkpoints120s"][-1])
                self.assertEqual(p["calls"]["click"],3600)
                self.assertEqual(p["firstDragon"],165)
                for k in ("gold","goldPerSecond","miners","minerCost","fire"):
                    self.assertAlmostEqual(float(p["checkpoints120s"][4][k]),float(first["final"][k]),
                                           delta=1e-8*max(1,abs(float(first["final"][k]))))
                    if p["policy"]!="cutoff600":
                        self.assertAlmostEqual(float(p["checkpoints120s"][9][k]),float(second["final"][k]),
                                               delta=1e-8*max(1,abs(float(second["final"][k]))))

    def test_no_more_miner_purchases_after_policy_cutoff(self):
        for p in self.data["policies"]:
            cutoff=int(p["policy"].replace("cutoff",""))
            at=p["checkpoints120s"][cutoff//120-1]
            count=at["miners"]
            for item in p["checkpoints120s"][cutoff//120:]:
                self.assertEqual(item["miners"],count)
            self.assertEqual(int(p["final"]["miners"]),int(count))
            self.assertEqual(p["calls"]["minerSingle"],int(count))

    def test_bounded_final_gold_and_production(self):
        p={x["policy"]:x for x in self.data["policies"]}
        self.assertGreater(float(p["cutoff600"]["final"]["gold"]),float(p["cutoff1800"]["final"]["gold"]))
        self.assertGreater(float(p["cutoff1800"]["final"]["gold"]),float(p["cutoff2400"]["final"]["gold"]))
        self.assertLess(float(p["cutoff600"]["final"]["goldPerSecond"]),float(p["cutoff1800"]["final"]["goldPerSecond"]))
        self.assertLess(float(p["cutoff1800"]["final"]["goldPerSecond"]),float(p["cutoff2400"]["final"]["goldPerSecond"]))


if __name__=="__main__":
    unittest.main()
