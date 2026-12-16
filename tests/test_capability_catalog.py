"""Regression checks for the current capability inventory."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("capability_check", ROOT / "tools/check_capability_catalog.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)

class CapabilityCatalogTests(unittest.TestCase):
    def test_catalog_is_consistent(self):
        module.validate()

    def test_source_game_certification_not_accidentally_claimed(self):
        data = json.loads((ROOT / "docs/current-capabilities.json").read_text(encoding="utf-8"))
        self.assertTrue(all(not x["source_game_verified"] for x in data["features"]))

    def test_missing_features_are_explicit(self):
        data = json.loads((ROOT / "docs/current-capabilities.json").read_text(encoding="utf-8"))
        by_id = {x["id"]: x for x in data["features"]}
        for name in ("whole_game_source_parity", "human_elapsed_playtime_prediction"):
            self.assertEqual(by_id[name]["status"], "not_supported")
        self.assertEqual(by_id["reset_realized_credit_recovery"]["status"], "partial")

if __name__ == "__main__":
    unittest.main()
