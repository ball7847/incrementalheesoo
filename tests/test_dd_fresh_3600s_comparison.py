"""DD 3600s original Chromium one-Miner vs bulk policies with frozen early-reference audit."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/dd"


class DDFresh3600ComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def get(name):return json.loads((ROOT/name).read_text(encoding="utf-8"))
        cls.data=get("fresh-miner-comparison-3600s-summary.json")
        cls.short=get("fresh-miner-dragon-600s-summary.json")
        cls.medium=get("fresh-miner-dragon-1200s-summary.json")

    def test_source_version_and_scope(self):
        d=self.data
        self.assertEqual(d["source_commit"],self.short["source_commit"])
        self.assertEqual(d["source_commit"],self.medium["source_commit"])
        self.assertEqual(d["source_files_checked"],22)
        self.assertEqual(d["matching_deployed_sha256"],20)
        self.assertEqual(d["recorded_deployment_conflicts"],2)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["normal_human_play_verified"])
        self.assertEqual(d["full_checkpoint_count"],7200)
        self.assertEqual(d["stored_120s_checkpoint_count"],60)

    def test_earlier_frozen_game_path_is_same(self):
        first={p["policy"]:p for p in self.short["policies"]}
        second={p["policy"]:p for p in self.medium["policies"]}
        self.assertEqual({p["policy"] for p in self.data["policies"]},{"miner-one","miner-buy-max"})
        for p in self.data["policies"]:
            with self.subTest(policy=p["policy"]):
                self.assertEqual(p["checkpoint_count"],3600)
                self.assertEqual(len(p["checkpoints120s"]),30)
                self.assertEqual([x["seconds"] for x in p["checkpoints120s"]],list(range(120,3601,120)))
                self.assertEqual(p["final"],p["checkpoints120s"][-1])
                self.assertEqual(p["calls"]["click"],3600)
                for field in ("firstMiner","firstGold200","firstDragon"):
                    self.assertEqual(p[field],first[p["policy"]][field])
                    self.assertEqual(p[field],second[p["policy"]][field])
                for time,ref in ((600,first[p["policy"]]["final"]),(1200,second[p["policy"]]["final"])):
                    saved=p["checkpoints120s"][time//120-1]
                    for field in ("gold","goldPerSecond","miners","minerCost","fire"):
                        self.assertAlmostEqual(float(saved[field]),float(ref[field]),delta=1e-8*max(1,abs(float(ref[field]))))

    def test_source_policy_comparison_terminal(self):
        d={p["policy"]:p for p in self.data["policies"]}
        self.assertEqual(d["miner-one"]["final"]["miners"],"1")
        self.assertEqual(d["miner-buy-max"]["final"]["miners"],"93")
        self.assertEqual(d["miner-one"]["firstDragon"],120)
        self.assertEqual(d["miner-buy-max"]["firstDragon"],166)
        self.assertGreater(float(d["miner-buy-max"]["final"]["gold"]),float(d["miner-one"]["final"]["gold"]))
        self.assertEqual(d["miner-buy-max"]["calls"]["minerBulkNoops"],1)
        self.assertEqual(d["miner-buy-max"]["calls"]["minerBulkAttempts"],94)


if __name__=="__main__":
    unittest.main()
