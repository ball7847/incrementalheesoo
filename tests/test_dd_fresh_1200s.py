"""Frozen original Chromium DodecaDragons 1200s source milestone regression."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "games/dd/fresh-miner-dragon-600s-summary.json"
EXTENDED = ROOT / "games/dd/fresh-miner-dragon-1200s-summary.json"


class DDFresh1200Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.data = json.loads(EXTENDED.read_text(encoding="utf-8"))

    def test_source_scope_and_counts(self):
        d = self.data
        self.assertEqual(d["source_commit"], self.ref["source_commit"])
        self.assertEqual(d["source_git_files_checked"], 22)
        self.assertEqual(d["matching_deployed_sha256"], 20)
        self.assertEqual(d["recorded_deployment_conflicts"], 2)
        self.assertEqual(d["horizon_seconds"], 1200)
        self.assertEqual(d["full_checkpoint_count"], 3600)
        self.assertEqual(d["stored_every_60s_checkpoint_count"], 60)
        self.assertEqual(d["model_level"], "M2")
        self.assertFalse(d["automatic_balance_ready"])
        self.assertFalse(d["normal_human_play_verified"])

    def test_all_paths_match_600s_frozen_reference(self):
        original = {x["policy"]: x for x in self.ref["policies"]}
        names = {"miner-one", "miner-buy-max", "miner-reinvest"}
        self.assertEqual({x["policy"] for x in self.data["policies"]}, names)
        for row in self.data["policies"]:
            with self.subTest(policy=row["policy"]):
                reference = original[row["policy"]]
                points = row["checkpoints60s"]
                self.assertEqual(len(points), 20)
                self.assertEqual([p["seconds"] for p in points], list(range(60, 1201, 60)))
                self.assertEqual(row["checkpoint_count"], 1200)
                for field in ("firstMiner", "firstDragon", "firstGold200"):
                    self.assertEqual(row[field], reference[field])
                at600 = points[9]
                for field in ("gold", "goldPerSecond", "miners", "fire"):
                    self.assertAlmostEqual(float(at600[field]), float(reference["final"][field]), delta=1e-8 * max(1, abs(float(reference["final"][field]))))
                self.assertEqual(points[-1], row["final"])
                self.assertTrue(all(float(p["gold"]) >= 0 for p in points))

    def test_1200_second_policy_scope(self):
        rows = {p["policy"]: p for p in self.data["policies"]}
        self.assertEqual(rows["miner-one"]["firstDragon"], 120)
        self.assertEqual(rows["miner-reinvest"]["firstDragon"], 165)
        self.assertEqual(rows["miner-buy-max"]["firstDragon"], 166)
        self.assertEqual(rows["miner-reinvest"]["final"]["miners"], "75")
        self.assertEqual(rows["miner-buy-max"]["final"]["miners"], "75")
        self.assertGreater(float(rows["miner-reinvest"]["final"]["gold"]), float(rows["miner-buy-max"]["final"]["gold"]))
        self.assertEqual(rows["miner-buy-max"]["calls"]["minerBulkNoops"], 1)
        self.assertEqual(rows["miner-buy-max"]["calls"]["minerBulkAttempts"], 76)


if __name__ == "__main__":
    unittest.main()
