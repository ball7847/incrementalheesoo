import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text())


class EvidenceTest(unittest.TestCase):
    def test_deployment_counts_and_scope(self):
        games = load("sources/games.json")
        rows = load("sources/deployment-evidence.json")
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        self.assertEqual({row["game_id"] for row in rows}, {game["id"] for game in games})
        for game in games:
            with self.subTest(game=game["id"]):
                subset = [row for row in rows if row["game_id"] == game["id"]]
                self.assertEqual(len(subset), game["sample_total"])
                self.assertIsNone(game["content_total"])
                matches = 0
                for row in subset:
                    self.assertEqual(row["comparison_commit"], game["comparison_commit"])
                    self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
                    self.assertGreater(row["bytes"], 0)
                    match = row["observed_git_blob_sha1"] == row["expected_git_blob_sha1"]
                    self.assertEqual(row["status"], "VERIFIED" if match else "CONFLICT")
                    matches += match
                self.assertEqual(matches, game["sample_verified"])
                self.assertEqual(game["deployment_match_status"],
                                 "VERIFIED" if matches == len(subset) else "CONFLICT")

    def test_record_schema_distinguishes_unknown_and_verified(self):
        schema = load("schemas/record.schema.json")
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        record = {
            "id": "ce/example", "game_id": "ce", "version_id": "sample", "kind": "formula",
            "name": {"original": "Schema fixture"}, "status": "UNVERIFIED", "basis": "none",
            "observed_on": "2026-12-10", "data": {}, "evidence": [],
        }
        self.assertTrue(validator.is_valid(record))
        self.assertFalse(validator.is_valid({**record, "status": "VERIFIED"}))
        self.assertFalse(validator.is_valid({**record, "status": "CONFLICT"}))


if __name__ == "__main__":
    unittest.main()
