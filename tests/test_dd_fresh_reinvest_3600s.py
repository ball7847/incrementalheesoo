"""Pinned original DD 3600s miner reinvest source observations and prior checkpoints."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]


class DDFreshReinvest3600Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base=ROOT/"games/dd"
        cls.long=json.loads((base/"fresh-miner-reinvest-3600s-summary.json").read_text(encoding="utf-8"))
        cls.prev=json.loads((base/"fresh-miner-dragon-1200s-summary.json").read_text(encoding="utf-8"))
        cls.short=json.loads((base/"fresh-miner-dragon-600s-summary.json").read_text(encoding="utf-8"))

    def test_source_evidence_boundary(self):
        d=self.long
        self.assertEqual(d["source_commit"],self.prev["source_commit"])
        self.assertEqual(d["source_commit"],self.short["source_commit"])
        self.assertEqual(d["source_sha256_files_checked"],22)
        self.assertEqual(d["matching_deployed_sha256"],20)
        self.assertEqual(d["recorded_deployment_conflicts"],2)
        self.assertEqual(d["time_basis"],"synthetic_game_seconds")
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["normal_human_play_verified"])

    def test_single_policy_and_checkpoint_horizon(self):
        d=self.long
        self.assertEqual(d["policy_id"],"miner-reinvest")
        self.assertEqual(d["horizon_seconds"],3600)
        self.assertEqual(d["full_checkpoint_count"],3600)
        self.assertEqual(d["stored_120s_checkpoint_count"],30)
        self.assertEqual([p["seconds"] for p in d["checkpoints120s"]],list(range(120,3601,120)))
        self.assertEqual(d["calls"],{"click":3600,"minerSingle":93,"minerBulk":0,"dragon":1})
        self.assertEqual(d["final"],d["checkpoints120s"][-1])
        self.assertEqual(d["final"]["miners"],"93")
        self.assertEqual(d["firstDragon"],165)

    def test_original_frozen_600_and_1200_slices(self):
        d=self.long
        ref600=next(p for p in self.short["policies"] if p["policy"]=="miner-reinvest")
        ref1200=next(p for p in self.prev["policies"] if p["policy"]=="miner-reinvest")
        self.assertEqual(d["firstMiner"],ref600["firstMiner"])
        self.assertEqual(d["firstGold200"],ref600["firstGold200"])
        self.assertEqual(d["firstDragon"],ref600["firstDragon"])
        for seconds,ref in ((600,ref600["final"]),(1200,ref1200["final"])):
            observed=d["checkpoints120s"][seconds//120-1]
            for key in ("gold","goldPerSecond","miners","minerCost","fire"):
                with self.subTest(seconds=seconds,key=key):
                    self.assertAlmostEqual(float(observed[key]),float(ref[key]),delta=max(1,abs(float(ref[key])))*1e-8)
            self.assertEqual(observed["unlocks"],ref["unlocks"])

    def test_terminal_state_is_a_balance_not_cumulative_gold(self):
        d=self.long
        self.assertAlmostEqual(float(d["final"]["gold"]),36824.344268022694,delta=1e-5)
        self.assertAlmostEqual(float(d["final"]["goldPerSecond"]),564.9171960813179,delta=1e-6)
        self.assertGreater(float(d["final"]["minerCost"]),float(d["final"]["gold"]))
        # Consecutive saved samples can fall when an expensive miner is bought;
        # a negative 120s wallet delta is NOT negative production.
        gold=[float(p["gold"]) for p in d["checkpoints120s"]]
        self.assertTrue(any(b<a for a,b in zip(gold,gold[1:])))


if __name__=="__main__":
    unittest.main()
