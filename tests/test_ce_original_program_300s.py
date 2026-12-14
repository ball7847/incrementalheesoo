"""CE source pinned 299.97-second two-Program schedule outcomes."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "games/ce"


class CEOriginal300sTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.long = json.loads((ROOT/"original-program-300s-summary.json").read_text(encoding="utf8"))
        cls.early = json.loads((ROOT/"program-schedules-browser-summary.json").read_text(encoding="utf8"))

    def test_version_and_source_contract(self):
        x=self.long
        self.assertEqual(x["version_id"],self.early["version_id"])
        self.assertEqual(x["source_sha256_files_checked"],13)
        self.assertEqual(x["ticks_per_policy"],9090)
        self.assertEqual(x["checkpoint_count_per_policy"],303)
        self.assertEqual(x["observed_end_seconds"],299.97)
        self.assertEqual(x["model_level"],"M2")
        self.assertFalse(x["normal_human_play_verified"])
        self.assertFalse(x["automatic_balance_ready"])

    def test_policy_provenance_and_early_milestones(self):
        rows={p["policy"]:p for p in self.long["policies"]}
        ref={p["policy"]:p for p in self.early["policies"]}
        self.assertEqual(set(rows),{"alternate-inc-mine","rotate-inc-memory-mine"})
        for k,v in rows.items():
            self.assertEqual(v["firstMoneyPositive"],ref[k]["firstMoneyPositive"])
            self.assertEqual(v["firstDigitTwo"],ref[k]["firstDigitTwo"])
            self.assertEqual(v["eventCount"],303)
            self.assertEqual(v["final"]["seconds"],299.97)
            self.assertEqual(v["final"]["firstCpuUpgrade"],0)
            self.assertEqual(v["final"]["firstBaseUpgrade"],0)

    def test_frozen_terminal_source_values(self):
        rows={p["policy"]:p for p in self.long["policies"]}
        first,second=rows["alternate-inc-mine"]["final"],rows["rotate-inc-memory-mine"]["final"]
        self.assertEqual(first["digits"],"1")
        self.assertEqual(second["digits"],"6")
        self.assertEqual(first["base"],"2")
        self.assertEqual(second["base"],"2")
        self.assertAlmostEqual(float(first["money"]),0.00498267,places=8)
        self.assertAlmostEqual(float(second["money"]),0.04675077,places=8)
        self.assertGreater(float(second["money"]),float(first["money"]))
        self.assertGreater(float(second["moneyPerSecond"]),float(first["moneyPerSecond"]))


if __name__=="__main__":
    unittest.main()
