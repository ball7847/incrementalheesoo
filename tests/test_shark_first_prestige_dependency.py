"""Frozen source-native purchase gate and cumulative Prestige threshold matrix."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SAMPLE=ROOT/"games/shark/first-prestige-dependency-samples.json"

class SharkPrestigeDependencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_source_scope_and_count(self):
        d=self.data
        self.assertEqual(d["start_state_provenance"], "injected")
        self.assertEqual(d["model_level"], "M0")
        self.assertFalse(d["normal_play_verified"])
        self.assertFalse(d["automatic_balance_ready"])
        self.assertEqual(d["version_id"], "7c4003568bc62e070cb35e612674efce9ee2ef90")
        self.assertEqual(len(d["purchaseStates"]), 18)
        self.assertEqual(len(d["prestigeThresholds"]), 4)

    def test_every_source_native_upgrade_gate_and_first_cost(self):
        d=self.data
        expected={"s1":(3,"100"),"s2":(7,"1000000"),"s3":(15,"1e21")}
        for upg,(gate,cost) in expected.items():
            rows=[r for r in d["purchaseStates"] if r["upgrade"]==upg]
            self.assertEqual(len(rows),6)
            for row in rows:
                with self.subTest(upg=upg,level=row["sharkLevel"],funds=row["fundsTag"]):
                    self.assertEqual(row["requiredSharkLevel"],gate)
                    self.assertEqual(row["price"],cost)
                    self.assertEqual(row["req"],row["sharkLevel"]>=gate)
                    self.assertTrue(row["unl"])
                    expected_purchase=row["sharkLevel"]>=gate and row["fundsTag"]!="below"
                    self.assertEqual(row["affordable"],expected_purchase)
                    self.assertEqual(row["levelAfter"],"1" if expected_purchase else "0")
                    if not expected_purchase:
                        self.assertEqual(row["fishAfter"],row["fishBefore"])

    def test_prestige_uses_cumulative_fish_not_wallet(self):
        rows={r["exponent"]:r for r in self.data["prestigeThresholds"]}
        self.assertEqual(set(rows),{35,36,37,40})
        for exp in rows:
            self.assertEqual(rows[exp]["canPrestige"],exp>=36)
            self.assertEqual(rows[exp]["firstPrestigeBonus"],0)
        self.assertEqual(rows[35]["reward"],"0")
        self.assertEqual(rows[36]["reward"],"1")
        self.assertEqual(rows[37]["reward"],"2")
        self.assertEqual(rows[40]["reward"],"17")

if __name__=="__main__":
    unittest.main()
