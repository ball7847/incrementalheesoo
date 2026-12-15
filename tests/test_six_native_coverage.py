"""All six supplied original source mining inventories must remain explicit."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from balance.six_native_coverage import (
    GAME_IDS, _EXPECTED_MINED_RECORDS, audit_six_native_game_mining,
)

ROOT = Path(__file__).resolve().parents[1]


class SixNativeCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit_six_native_game_mining()

    def test_exact_six_original_games_and_full_mined_inventory(self):
        result = self.report
        self.assertEqual(result["status"], "all_six_original_mining_inventories_accounted_for")
        self.assertEqual(result["game_count"], 6)
        self.assertEqual(result["source_record_count"], 247)
        self.assertEqual(result["verified_source_record_count"], 247)
        self.assertEqual(result["resolved_source_dependency_count"], 170)
        self.assertEqual(result["unresolved_source_dependency_count"], 0)
        self.assertEqual([row["game_id"] for row in result["games"]], list(GAME_IDS))
        for game in result["games"]:
            self.assertEqual(game["record_count"],
                             _EXPECTED_MINED_RECORDS[game["game_id"]])
            self.assertEqual(game["source_evidence_record_count"],
                             game["record_count"])
            self.assertFalse(game["full_game_original_parity_certified"])
            self.assertFalse(game["automatic_balance_eligible"])

    def test_source_verified_does_not_mean_economy_model_parity(self):
        result = self.report
        self.assertEqual(result["full_original_game_parity_count"], 0)
        self.assertEqual(result["automatically_balance_eligible_game_count"], 0)
        self.assertFalse(result["external_original_source_bytes_verified_in_this_audit"])
        self.assertFalse(result["original_runtime_reexecuted_in_this_audit"])
        self.assertTrue(all(
            record["record_status"] == "original_source_evidence_recorded"
            and record["generic_simulator_status"] ==
                "not_certified_as_full_original_rule"
            for record in result["source_records"]))

    def test_mined_original_dependency_graph_integrity(self):
        records = {record["source_id"] for record in self.report["source_records"]}
        count = 0
        for game in self.report["games"]:
            for edge in game["dependencies"]:
                count += 1
                self.assertIn(edge["source_id"], records)
                self.assertIn(edge["target_id"], records)
                self.assertTrue(edge["target_id"].startswith(game["game_id"] + "/"))
        self.assertEqual(count, 170)

    def test_catalog_kind_breakdown_is_actual_source_not_generated(self):
        self.assertEqual(self.report["kind_counts"]["upgrade"], 73)
        self.assertEqual(self.report["kind_counts"]["formula"], 47)
        self.assertEqual(self.report["kind_counts"]["generator"], 7)
        self.assertEqual(self.report["kind_counts"]["prestige"], 11)

    def test_one_missing_original_source_record_is_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for id in GAME_IDS:
                location = root / "games" / id / "records.json"
                location.parent.mkdir(parents=True, exist_ok=True)
                location.write_bytes((ROOT / "games" / id / "records.json").read_bytes())
            for game in self.report["games"]:
                for witness in game["existing_scoped_gate_witness_paths"]:
                    dest = root / witness
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes((ROOT / witness).read_bytes())
            location = root / "games" / "shark" / "records.json"
            rows = json.loads(location.read_text())
            rows.pop()
            location.write_text(json.dumps(rows))
            with self.assertRaisesRegex(ValueError, "count mismatch"):
                audit_six_native_game_mining(root=root)

    def test_silent_unresolved_dependency_is_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for id in GAME_IDS:
                location = root / "games" / id / "records.json"
                location.parent.mkdir(parents=True, exist_ok=True)
                location.write_bytes((ROOT / "games" / id / "records.json").read_bytes())
            for game in self.report["games"]:
                for witness in game["existing_scoped_gate_witness_paths"]:
                    dest = root / witness
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes((ROOT / witness).read_bytes())
            location = root / "games" / "ce" / "records.json"
            rows = json.loads(location.read_text())
            first_with_links = next(item for item in rows if item.get("links"))
            first_with_links["links"][0]["target_id"] = "ce/does-not-exist"
            location.write_text(json.dumps(rows))
            with self.assertRaisesRegex(ValueError, "Unresolved mined source dependency"):
                audit_six_native_game_mining(root=root)


if __name__ == "__main__":
    unittest.main()
