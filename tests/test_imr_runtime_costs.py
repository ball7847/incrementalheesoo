import json
from pathlib import Path
import unittest

from games.imr.normalize_costs import build


ROOT = Path(__file__).resolve().parents[1]


class IMRRuntimeCostSnapshotTest(unittest.TestCase):
    def test_decimal_cost_snapshots_match_inventory(self):
        actual = build()
        saved = json.loads((ROOT / "games/imr/cost-records.json").read_text(encoding="utf-8"))
        self.assertEqual(actual, saved)
        self.assertEqual(len(actual), 955)
        self.assertEqual(len({r["id"] for r in actual}), 955)
        counts = {}
        for record in actual:
            group = record["data"]["cost_value_class"]
            counts[group] = counts.get(group, 0) + 1
            self.assertFalse(record["data"]["numeric_simulation_ready"])
            self.assertEqual(record["data"]["finite_source_value"], group != "nonfinite_engine_output")
            self.assertEqual(record["data"]["scope"], "runtime_registry_cost_snapshot")
            self.assertEqual(record["data"]["source_fields"]["cost"]["type"], "decimal")
            self.assertEqual(record["data"]["cost_decimal"],
                             record["data"]["source_fields"]["cost"]["value"])
            self.assertFalse(record["data"]["effect_verified"])
            self.assertFalse(record["data"]["dynamic_cost_formula_verified"])
            self.assertTrue(record["evidence"][0].get("sha256"))
        self.assertEqual(counts, {"standard_numeric": 445, "layered_exponent": 142,
                                  "nonfinite_engine_output": 368})

    def test_formula_records_do_not_collide(self):
        existing = json.loads((ROOT / "games/imr/records.json").read_text(encoding="utf-8"))
        self.assertTrue(set(r["id"] for r in build()).isdisjoint(
            r["id"] for r in existing))


if __name__ == "__main__":
    unittest.main()
