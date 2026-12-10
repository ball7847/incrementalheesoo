import json
from pathlib import Path
import unittest

from games.shark.normalize_costs import build

ROOT = Path(__file__).resolve().parents[1]


class SharkOriginalCostSamplesTest(unittest.TestCase):
    def test_all_117_records_match_original_runtime_snapshot(self):
        records = build()
        original = json.loads((ROOT / "games/shark/cost-records.json").read_text(encoding="utf-8"))
        self.assertEqual(records, original)
        self.assertEqual(len(records), 117)
        self.assertEqual(len({r["id"] for r in records}), 117)
        self.assertEqual(sum(len(r["data"]["sampled_cost_levels"]) for r in records), 351)
        self.assertTrue(all(r["status"] == "VERIFIED" and r["basis"] == "runtime"
                            for r in records))
        for record in records:
            self.assertFalse(record["data"]["numeric_simulation_ready"])
            self.assertFalse(record["data"]["purchase_rule_verified"])
            self.assertFalse(record["data"]["unlock_verified"])
            self.assertEqual(record["data"]["scope"], "fresh_state_cost_function_sample")
            self.assertEqual([x["level"] for x in record["data"]["sampled_cost_levels"]],[0,1,2])

    def test_original_formula_ids_and_cost_ids_are_disjoint(self):
        existing = json.loads((ROOT / "games/shark/records.json").read_text(encoding="utf-8"))
        self.assertTrue(set(r["id"] for r in build()).isdisjoint(
            x["id"] for x in existing))


if __name__ == "__main__":
    unittest.main()
