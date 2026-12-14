"""DodecaDragons first original Adult Dragon source UI price and Alchemy pacing."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDDragon2Native3600Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen=json.loads((ROOT/"fresh-dragon2-3600s-summary.json").read_text(encoding="utf8"))
        cls.original=json.loads((ROOT/"fresh-fire-alchemy-3600s-summary.json").read_text(encoding="utf8"))

    def test_provenance_and_original_time(self):
        x=self.frozen
        self.assertEqual(x["source_commit"],self.original["source_commit"])
        self.assertEqual(x["source_git_files_checked"],22)
        self.assertEqual(x["source_matches_deployed_sha256"],20)
        self.assertEqual(x["recorded_deployment_conflicts"],2)
        self.assertEqual(x["horizon_seconds"],3600)
        self.assertEqual(x["full_checkpoint_count"],7200)
        self.assertEqual(x["stored_120s_checkpoint_count"],60)
        self.assertEqual(x["model_level"],"M2")
        self.assertFalse(x["normal_human_play_verified"])
        self.assertFalse(x["automatic_balance_ready"])

    def test_reference_600s_and_no_evolution_control(self):
        source=next(x for x in self.original["policies"] if x["policy"]=="fire-upgrades")
        rows={p["policy"]:p for p in self.frozen["policies"]}
        self.assertEqual(set(rows),{"fire-hold-dragon1","fire-dragon2"})
        control=rows["fire-hold-dragon1"]
        self.assertEqual(control["final"]["dragonStage"],1)
        self.assertEqual(control["alchemyAt"],source["alchemyAt"])
        self.assertEqual(control["fireUnlockedAt"],source["fireUnlockedAt"])
        self.assertIsNone(control["dragon2At"])
        for k in ("gold","goldPerSecond","goldPerClick","miners","minerCost","fire"):
            self.assertAlmostEqual(float(control["final"][k]),float(source["final"][k]),
                                   delta=1e-8*max(1,abs(float(source["final"][k]))))
        for p in rows.values():
            self.assertEqual([x["seconds"] for x in p["checkpoints120s"]],list(range(120,3601,120)))
            self.assertEqual(p["firstDragon"],165)
            self.assertEqual(p["fireUnlockedAt"],601)
            self.assertEqual(p["calls"]["click"],3600)
            self.assertEqual(p["calls"]["minerSingle"],62)

    def test_real_source_adult_dragon_ui_and_faster_alchemy(self):
        rows={p["policy"]:p for p in self.frozen["policies"]}
        hold=rows["fire-hold-dragon1"]
        adult=rows["fire-dragon2"]
        self.assertEqual(adult["dragon2At"],1955)
        self.assertEqual(adult["calls"]["dragon2"],1)
        self.assertEqual(adult["final"]["dragonStage"],2)
        self.assertEqual(adult["firstAlchemyGoldAt"],2250)
        self.assertEqual(adult["alchemyAt"],2250)
        self.assertEqual(hold["alchemyAt"],2719)
        self.assertLess(adult["alchemyAt"],hold["alchemyAt"])
        self.assertEqual(adult["calls"]["fireUpgrades"],[8,8,8,8,8])
        self.assertEqual(adult["final"]["unlocks"],3)
        self.assertGreater(float(adult["final"]["gold"]),float(hold["final"]["gold"]))
        self.assertGreater(float(adult["final"]["goldPerSecond"]),float(hold["final"]["goldPerSecond"]))
        self.assertGreater(float(adult["final"]["fire"]),float(hold["final"]["fire"]))


if __name__=="__main__":
    unittest.main()
