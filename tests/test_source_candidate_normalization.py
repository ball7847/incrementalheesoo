import json
from pathlib import Path
import unittest

from tools.normalize_source_candidates import normalize

ROOT = Path(__file__).resolve().parents[1]


class SourceCandidateNormalizationTest(unittest.TestCase):
    def test_tpt_declarations_are_reproducible_and_partial(self):
        normalized = normalize("tpt")
        saved = json.loads((ROOT / "games/tpt/declaration-records.json").read_text(encoding="utf-8"))
        self.assertEqual(normalized, saved)
        self.assertEqual(len(normalized), 531)
        self.assertEqual(len({r["id"] for r in normalized}), 531)
        for r in normalized:
            self.assertEqual(r["data"]["scope"], "static_declaration_only")
            self.assertFalse(r["data"]["runtime_effect_verified"])
            self.assertFalse(r["data"]["cost_formula_verified"])
            self.assertIsInstance(r["data"]["dynamic_callbacks"], list)
            self.assertRegex(r["evidence"][0]["sha256"], r"^[0-9a-f]{64}$")

    def test_dd_states_and_labels_are_reproducible(self):
        normalized = normalize("dd")
        saved = json.loads((ROOT / "games/dd/state-records.json").read_text(encoding="utf-8"))
        self.assertEqual(normalized, saved)
        self.assertEqual(len(normalized), 244)
        self.assertEqual(
            sum(r["data"]["scope"] == "initial_state_declaration_only" for r in normalized), 235
        )
        self.assertEqual(
            sum(r["data"]["scope"] == "static_label_only" for r in normalized), 9
        )
        self.assertEqual(len({r["id"] for r in normalized}), 244)
        self.assertTrue(all(r["data"]["runtime_effect_verified"] is False for r in normalized))

    def test_new_namespaces_do_not_collide_with_existing_records(self):
        for game in ("tpt", "dd"):
            base = ROOT / "games" / game
            existing = json.loads((base / "records.json").read_text(encoding="utf-8"))
            other_ids = {r["id"] for r in existing}
            for filename in ("cost-records.json", "achievement-records.json"):
                if (base / filename).is_file():
                    other_ids.update(r["id"] for r in json.loads(
                        (base / filename).read_text(encoding="utf-8")))
            self.assertTrue(other_ids.isdisjoint(r["id"] for r in normalize(game)))


if __name__ == "__main__":
    unittest.main()
