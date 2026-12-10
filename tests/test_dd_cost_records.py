import json
from pathlib import Path
import unittest

from games.dd.normalize_costs import build


ROOT = Path(__file__).resolve().parents[1]


class DodecaStaticCostsTest(unittest.TestCase):
    def test_generated_cost_records_match_committed_snapshot(self):
        actual = build()
        saved = json.loads((ROOT / "games/dd/cost-records.json").read_text(encoding="utf-8"))
        self.assertEqual(actual, saved)
        self.assertEqual(len(actual), 153)
        self.assertEqual(len({row["id"] for row in actual}), len(actual))
        for record in actual:
            self.assertEqual(record["data"]["scope"], "static_constant_only")
            self.assertFalse(record["data"]["effect_verified"])
            self.assertFalse(record["data"]["cost_formula_verified"])
            self.assertFalse(record["data"]["unlock_verified"])
            self.assertRegex(record["evidence"][0]["sha256"], r"^[a-f0-9]{64}$")

    def test_research_record_namespace_does_not_collide(self):
        existing = json.loads((ROOT / "games/dd/records.json").read_text(encoding="utf-8"))
        self.assertTrue(set(r["id"] for r in build()).isdisjoint(r["id"] for r in existing))


if __name__ == "__main__":
    unittest.main()
