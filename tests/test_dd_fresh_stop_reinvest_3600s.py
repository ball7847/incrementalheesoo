"""Original DodecaDragons 1200-second reinvest cutoff vs 3600 saving trace."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDFreshSaving3600Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"fresh-stop-reinvest-3600s-summary.json").read_text(encoding="utf8"))
        cls.ref=json.loads((ROOT/"fresh-miner-dragon-1200s-summary.json").read_text(encoding="utf8"))
        cls.first=json.loads((ROOT/"fresh-miner-dragon-600s-summary.json").read_text(encoding="utf8"))

    def test_source_identity_and_gate(self):
        d=self.data
        self.assertEqual(d["source_commit"],self.ref["source_commit"])
        self.assertEqual(d["source_commit"],self.first["source_commit"])
        self.assertEqual(d["policy_id"],"miner-reinvest-stop-at1200")
        self.assertEqual(d["investment_cutoff_seconds"],1200)
        self.assertEqual(d["source_sha256_files_checked"],22)
        self.assertEqual(d["matching_deployed_sha256"],20)
        self.assertEqual(d["recorded_deployment_conflicts"],2)
        self.assertFalse(d["normal_human_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])
        self.assertEqual(d["model_level"],"M2")

    def test_3600_source_trace_and_stop_actions(self):
        d=self.data
        self.assertEqual(d["full_checkpoint_count"],3600)
        self.assertEqual(d["stored_120s_checkpoint_count"],30)
        self.assertEqual([p["seconds"] for p in d["checkpoints120s"]],list(range(120,3601,120)))
        self.assertEqual(d["final"],d["checkpoints120s"][-1])
        self.assertEqual(d["calls"],{"click":3600,"minerSingle":75,"minerBulk":0,"dragon":1})
        self.assertEqual(d["final"]["miners"],"75")
        self.assertEqual(d["firstDragon"],165)
        self.assertAlmostEqual(float(d["final"]["gold"]),1045567.13112099,delta=1e-4)
        self.assertAlmostEqual(float(d["final"]["goldPerSecond"]),455.57838393654674,delta=1e-6)

    def test_first_600_and_1200_match_official_frozen_reference(self):
        d=self.data
        refs=[
            (600,next(p["final"] for p in self.first["policies"] if p["policy"]=="miner-reinvest")),
            (1200,next(p["final"] for p in self.ref["policies"] if p["policy"]=="miner-reinvest")),
        ]
        for seconds,ref in refs:
            checkpoint=d["checkpoints120s"][seconds//120-1]
            for k in ("gold","goldPerSecond","miners","minerCost","fire"):
                with self.subTest(seconds=seconds,key=k):
                    self.assertAlmostEqual(float(checkpoint[k]),float(ref[k]),delta=1e-8*max(1,abs(float(ref[k]))))
            self.assertEqual(checkpoint["unlocks"],ref["unlocks"])

    def test_no_further_miners_after_1200(self):
        checkpoints=self.data["checkpoints120s"]
        self.assertTrue(all(p["miners"]=="75" for p in checkpoints[9:]))
        gold=[float(p["gold"]) for p in checkpoints[9:]]
        self.assertTrue(all(b>a for a,b in zip(gold,gold[1:])))
        self.assertEqual(float(checkpoints[-1]["gold"]),float(self.data["final"]["gold"]))


if __name__=="__main__":
    unittest.main()
