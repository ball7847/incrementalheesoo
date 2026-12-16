import copy
import json
from pathlib import Path
import tempfile
import unittest

from importlib.util import module_from_spec, spec_from_file_location

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth-models/source_event_checkpoint_index.py"
spec = spec_from_file_location("source_event_checkpoint_index", SCRIPT)
module = module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    return json.loads((ROOT / "growth-models/source-event-checkpoints.json").read_text(encoding="utf-8"))


class CheckpointCatalogTests(unittest.TestCase):
    def test_six_games_and_no_clock_conversion(self):
        raw = fixture()
        snapshot = copy.deepcopy(raw)
        result = module.validate_checkpoint_catalog(raw)
        self.assertEqual(raw, snapshot)
        self.assertEqual(result["source_game_count"], 6)
        self.assertEqual(result["observation_count"], 25)
        self.assertFalse(result["source_clock_conversion_performed"])
        self.assertFalse(result["automatic_balance_ready"])
        ad = next(x for x in result["observations"] if x["game"] == "ad")
        self.assertEqual(ad["value_unit"], "count_not_timestamp")
        self.assertFalse(ad["exact_event_timestamp_known"])

    def test_reset_origin_and_zero_count_stay_distinct(self):
        observations = module.validate_checkpoint_catalog(fixture())["observations"]
        shark = next(x for x in observations if x["id"] == "shark-second-ready-p1")
        self.assertEqual(shark["time_origin"], "since_first_reset")
        idle = next(x for x in observations
                    if x["id"] == "ad-idle-first-dimension-bought")
        self.assertEqual(idle["observed_value"], "0")
        self.assertFalse(idle["exact_event_timestamp_known"])

    def test_tampered_numeric_and_clock_rejected(self):
        raw = fixture()
        raw["events"][0]["expected_value"] = "1"
        with self.assertRaisesRegex(ValueError, "observation changed"):
            module.validate_checkpoint_catalog(raw)
        raw = fixture()
        raw["source_games"]["shark"]["clock_value"] = "wall_time"
        with self.assertRaisesRegex(ValueError, "time-axis evidence"):
            module.validate_checkpoint_catalog(raw)

    def test_tampered_sha_rejected(self):
        raw = fixture()
        raw["source_games"]["tpt"]["sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "SHA differs"):
            module.validate_checkpoint_catalog(raw)

    def test_invalid_claim_or_count_time_rejected(self):
        raw = fixture()
        raw["original_full_game_parity_verified"] = True
        with self.assertRaises(ValueError):
            module.validate_checkpoint_catalog(raw)
        raw = fixture()
        next(row for row in raw["events"] if row["value_unit"] == "count_not_timestamp")["time_origin"] = "fresh_start"
        with self.assertRaisesRegex(ValueError, "not a time"):
            module.validate_checkpoint_catalog(raw)

if __name__ == "__main__":
    unittest.main()
