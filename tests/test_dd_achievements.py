import json
from pathlib import Path
import unittest

from games.dd.normalize_achievements import build

ROOT = Path(__file__).resolve().parents[1]


class AchievementSnapshotTest(unittest.TestCase):
    def test_snapshot_matches_verified_static_constants(self):
        records = build()
        saved = json.loads((ROOT / "games/dd/achievement-records.json").read_text(encoding="utf-8"))
        self.assertEqual(records, saved)
        self.assertEqual(len(records), 300)
        self.assertEqual(len({x["id"] for x in records}), 300)
        for entry in records:
            self.assertEqual(entry["kind"], "achievement")
            self.assertFalse(entry["data"]["effect_verified"])
            self.assertFalse(entry["data"]["requirement_semantics_verified"])

    def test_achievement_and_cost_namespaces_are_disjoint(self):
        costs = json.loads((ROOT / "games/dd/cost-records.json").read_text(encoding="utf-8"))
        self.assertTrue({x["id"] for x in build()}.isdisjoint(x["id"] for x in costs))


if __name__ == "__main__":
    unittest.main()
