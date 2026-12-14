"""Shark official 7200s post-Prestige source: Shard saving versus immediate p1."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/shark"


class SharkSecondPrestige7200sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new=json.loads((ROOT/"second-prestige-7200s-summary.json").read_text(encoding="utf8"))
        cls.old=json.loads((ROOT/"second-prestige-browser-summary.json").read_text(encoding="utf8"))

    def test_official_original_source_and_scope(self):
        x=self.new
        self.assertEqual(x["version_id"],self.old["version_id"])
        self.assertEqual(x["source_files_sha256_checked"],56)
        self.assertEqual(x["first_prestige_original_seconds"],6387.1)
        self.assertEqual(x["after_first_prestige_observation_limit_seconds"],7200)
        self.assertEqual(x["model_level"],"M2")
        self.assertFalse(x["normal_human_play_verified"])
        self.assertFalse(x["automatic_balance_ready"])

    def test_original_first_3600s_is_reproduced_and_not_infinite(self):
        rows={p["policy"]:p for p in self.new["policies"]}
        old={p["policy"]:p for p in self.old["policies"]}
        self.assertEqual(set(rows),{"save-shard","buy-p1"})
        kept=rows["save-shard"]
        self.assertIsNone(old["save-shard"]["secondReset"])
        self.assertIsNone(old["save-shard"]["secondReadySinceFirstReset"])
        self.assertEqual(kept["at3600"]["fish"],old["save-shard"]["final"]["fish"])
        self.assertEqual(kept["at3600"]["totalFish"],old["save-shard"]["final"]["totalFish"])
        self.assertEqual(kept["at3600"]["sharkLevel"],old["save-shard"]["final"]["sharkLevel"])
        self.assertFalse(kept["at3600"]["canPrestige"])
        self.assertIsNone(kept["secondPrestigeMissingReason"])

    def test_shard_saving_eventually_reaches_second_prestige(self):
        rows={p["policy"]:p for p in self.new["policies"]}
        kept,bought=rows["save-shard"],rows["buy-p1"]
        self.assertEqual(kept["firstReady"],6387)
        self.assertEqual(kept["firstReset"],6387.1)
        self.assertEqual(kept["secondReadySinceFirstReset"],6387.1)
        self.assertEqual(kept["secondReset"],12774.3)
        self.assertEqual(kept["reset"]["before"]["times"],1)
        self.assertEqual(kept["reset"]["after"]["times"],2)
        self.assertEqual(kept["reset"]["after"]["shards"],"2")
        self.assertEqual(kept["reset"]["after"]["p1"],"0")
        self.assertEqual(kept["checkpointCount"],53)
        self.assertAlmostEqual(kept["secondReadySinceFirstReset"] / bought["secondReadySinceFirstReset"],
                               3.0332431020563235,delta=1e-9)

    def test_p1_source_path_is_unchanged(self):
        rows={p["policy"]:p for p in self.new["policies"]}
        bought=rows["buy-p1"]
        prior=next(p for p in self.old["policies"] if p["policy"]=="buy-p1")
        self.assertEqual(bought["secondReadySinceFirstReset"],prior["secondReadySinceFirstReset"])
        self.assertEqual(bought["secondReset"],prior["secondReset"])
        self.assertEqual(bought["final"]["fish"],prior["final"]["fish"])
        self.assertEqual(bought["final"]["p1"],"1")
        self.assertEqual(bought["final"]["times"],2)
        self.assertEqual(bought["final"]["lifetimeShards"],"2")
        self.assertEqual(bought["checkpointCount"],17)


if __name__=="__main__":
    unittest.main()
