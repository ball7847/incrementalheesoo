"""Regression: IMR actual original Rank2 600s post-reset Muscler rebuild."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]/"games/imr"


class IMRRank2Rebuild600sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"rank2-reinvest-600s-summary.json").read_text(encoding="utf8"))
        cls.prior=json.loads((ROOT/"second-rank-180s-summary.json").read_text(encoding="utf8"))

    def test_source_and_limits(self):
        d=self.data
        self.assertEqual(d["version_id"],self.prior["version_id"])
        self.assertEqual(d["source_sha256_files_checked"],46)
        self.assertEqual(d["horizon_game_seconds"],600)
        self.assertEqual(d["model_level"],"M2")
        self.assertFalse(d["normal_human_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])

    def test_first_180_seconds_reproduce_source(self):
        ref={p["policy"]:p for p in self.prior["policies"]}
        self.assertEqual({p["policy"] for p in self.data["policies"]},set(ref))
        for p in self.data["policies"]:
            with self.subTest(policy=p["policy"]):
                self.assertEqual(p["at100"],ref[p["policy"]]["at100"])
                self.assertEqual(p["at180"],ref[p["policy"]]["final"])
                self.assertEqual(p["secondRankAt"],ref[p["policy"]]["secondRankAt"])

    def test_rebuild_has_correct_original_buttons_and_new_rank(self):
        rows={p["policy"]:p for p in self.data["policies"]}
        for k in (3,5):
            hold,buy=rows[f"rank{k}-hold"],rows[f"rank{k}-buy"]
            self.assertIsNone(hold["postRank2FirstMusclerAt"])
            self.assertEqual(buy["postRank2FirstMusclerAt"],180.05)
            self.assertEqual(buy["counts"]["muscler"],2*k)
            self.assertEqual(buy["counts"]["rank"],2)
            self.assertEqual(buy["final"]["rank"],"2")
            self.assertEqual(buy["final"]["muscler"],str(k))
            self.assertEqual(hold["final"]["rank"],"1")
            self.assertEqual(hold["final"]["muscler"],str(k))
            self.assertEqual(float(buy["final"]["massPerSecond"]),float(hold["final"]["massPerSecond"]))
            self.assertLess(float(buy["final"]["mass"]),float(hold["final"]["mass"]))

    def test_bounded_600s_balance_gap(self):
        x={p["policy"]:p for p in self.data["policies"]}
        gap3=float(x["rank3-hold"]["final"]["mass"])-float(x["rank3-buy"]["final"]["mass"])
        gap5=float(x["rank5-hold"]["final"]["mass"])-float(x["rank5-buy"]["final"]["mass"])
        self.assertAlmostEqual(gap3,562.81298618148,delta=1e-5)
        self.assertAlmostEqual(gap5,819.7506864668394,delta=1e-5)


if __name__=="__main__":
    unittest.main()
