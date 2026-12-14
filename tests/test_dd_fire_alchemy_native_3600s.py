"""Frozen fresh Chromium DodecaDragons Fire-upgrades→Alchemy original UI source milestone."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDFireAlchemy3600sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):return json.loads((ROOT/name).read_text(encoding="utf8"))
        cls.data=read("fresh-fire-alchemy-3600s-summary.json")
        cls.ref600=read("fresh-miner-dragon-600s-summary.json")
        cls.no_fire=read("fresh-cutoff-sweep-3600s-summary.json")

    def test_source_evidence_scope(self):
        d=self.data
        self.assertEqual(d["source_commit"],self.ref600["source_commit"])
        self.assertEqual(d["source_commit"],self.no_fire["source_commit"])
        self.assertEqual(d["source_git_files_checked"],22)
        self.assertEqual(d["source_matches_deployed"],20)
        self.assertEqual(d["source_deployment_conflicts"],2)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["normal_human_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])
        self.assertEqual(d["horizon_seconds"],3600)
        self.assertEqual(d["full_checkpoint_count"],7200)
        self.assertEqual(d["stored_120s_checkpoint_count"],60)

    def test_controls_have_identical_original_first_600s(self):
        ref=next(p for p in self.ref600["policies"] if p["policy"]=="miner-reinvest")
        rows={p["policy"]:p for p in self.data["policies"]}
        self.assertEqual(set(rows),{"save-only","fire-upgrades"})
        for p in rows.values():
            self.assertEqual(p["checkpoint_count"],3600)
            self.assertEqual(len(p["checkpoints120s"]),30)
            self.assertEqual([s["seconds"] for s in p["checkpoints120s"]],list(range(120,3601,120)))
            self.assertEqual(p["firstMiner"],ref["firstMiner"])
            self.assertEqual(p["firstDragon"],ref["firstDragon"])
            self.assertEqual(p["calls"]["click"],3600)
            self.assertEqual(p["calls"]["minerSingle"],62)
            first600=p["checkpoints120s"][4]
            for k in ("gold","goldPerSecond","goldPerClick","miners","minerCost","fire"):
                self.assertAlmostEqual(float(first600[k]),float(ref["final"][k]),delta=1e-8*max(1,abs(float(ref["final"][k]))))

    def test_real_source_ui_fire_and_alchemy_unlock(self):
        a,b={p["policy"]:p for p in self.data["policies"]}.values()
        if a["policy"]!="save-only":a,b=b,a
        self.assertIsNone(a["fireUnlockedAt"])
        self.assertIsNone(a["alchemyAt"])
        self.assertEqual(a["final"]["unlocks"],1)
        self.assertEqual(b["fireUnlockedAt"],601)
        self.assertEqual(b["firstAlchemyGoldAt"],2719)
        self.assertEqual(b["alchemyAt"],2719)
        self.assertEqual(b["calls"]["fireUnlock"],1)
        self.assertEqual(b["calls"]["alchemyUnlock"],1)
        self.assertEqual(b["calls"]["fireUpgrades"],[8,8,8,8,7])
        self.assertEqual(b["final"]["unlocks"],3)
        self.assertEqual(b["final"]["fireUpgradesBought"],["8","8","8","8","7"])
        self.assertGreater(float(b["final"]["gold"]),float(a["final"]["gold"]))
        self.assertGreater(float(b["final"]["goldPerSecond"]),float(a["final"]["goldPerSecond"]))

    def test_save_only_matches_frozen_3600s_original(self):
        baseline=next(p for p in self.no_fire["policies"] if p["policy"]=="cutoff600")
        save=next(p for p in self.data["policies"] if p["policy"]=="save-only")
        for k in ("gold","goldPerSecond","miners","minerCost","fire"):
            self.assertAlmostEqual(float(save["final"][k]),float(baseline["final"][k]),delta=1e-8*max(1,abs(float(baseline["final"][k]))))


if __name__=="__main__":
    unittest.main()
