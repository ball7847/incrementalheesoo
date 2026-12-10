from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from database.query import (
    audit, build_index, connect_existing, find_candidates, find_records,
    find_relationships, format_mermaid, populate,
)


ROOT = Path(__file__).resolve().parents[1]


class DatabaseQueryTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        shutil.copytree(ROOT / "sources", self.root / "sources")
        self.game = self.root / "games" / "ce"
        self.game.mkdir(parents=True)
        self.record = {
            "id": "ce/reboot", "game_id": "ce", "version_id": "v1", "kind": "prestige",
            "name": {"original": "Reboot 10%", "ko": "재시작"}, "basis": "deployed_code",
            "status": "VERIFIED", "observed_on": "2026-12-10", "data": {},
            "evidence": [{
                "url": "https://example.org/ce.js", "method": "runtime_observation",
                "sha256": "0" * 64, "path": "ce.js", "locator": "reset:42",
            }],
            "links": [{"relation": "requires", "target_id": "ce/points"}],
        }
        points = {
            **self.record, "id": "ce/points", "version_id": "v2", "kind": "currency",
            "name": {"original": "Points"}, "links": [],
        }
        self.write("records.json", [self.record, points])
        self.inventory = {
            "game_id": "ce", "version_id": "v1", "coverage_complete": False,
            "candidates": [{"id": "ce/reboot", "kind": "prestige", "status": "identified", "detail": "partial"}],
        }
        self.write("inventory.json", self.inventory)

    def write(self, name, payload):
        (self.game / name).write_text(json.dumps(payload), encoding="utf-8")

    def test_filters_and_evidence(self):
        with closing(sqlite3.connect(":memory:")) as connection:
            populate(connection, self.root)
            records = find_records(connection, game="ce", version="v1", kind="prestige", search="REBOOT")
            self.assertEqual(records, [self.record])
            self.assertEqual(find_records(connection, search="%"), [self.record])
            self.assertEqual(find_records(connection, search="재시작"), [self.record])
            self.assertEqual(find_records(connection, version="v2", kind="prestige"), [])
            rows = find_candidates(connection, game="ce", version="v1", kind="prestige")
            self.assertEqual([row["candidate"] for row in rows], self.inventory["candidates"])
            self.assertEqual(connection.execute("SELECT locator FROM evidence LIMIT 1").fetchone()[0], "reset:42")

    def test_unresolved_links_are_version_local_and_denominator_is_gated(self):
        with closing(sqlite3.connect(":memory:")) as connection:
            populate(connection, self.root)
            report, = audit(connection, "ce")
            inventory, = report["inventories"]
            initial, later = report["versions"]
            self.assertEqual(inventory["candidate_count"], 1)
            self.assertEqual(inventory["candidate_analysis_detail_counts"], {"partial": 1})
            self.assertIsNone(inventory["confirmed_content_total"])
            self.assertIsNone(inventory["verified_fraction"])
            self.assertEqual(inventory["candidate_ids_linked_to_verified_records"], 1)
            self.assertEqual(initial["runtime_evidence_records"], 1)
            self.assertEqual(initial["unresolved_relationships"][0]["target_id"], "ce/points")
            self.assertEqual(later["unresolved_relationships"], [])
        self.write("inventory.json", {**self.inventory, "coverage_complete": True, "total_content": 1})
        with closing(sqlite3.connect(":memory:")) as connection:
            populate(connection, self.root)
            self.assertEqual(audit(connection, "ce")[0]["inventories"][0]["verified_fraction"], 1)

    def test_relationship_exports_keep_unresolved_targets(self):
        with closing(sqlite3.connect(":memory:")) as connection:
            populate(connection, self.root)
            edge, = find_relationships(connection, "ce", "v1")
            self.assertIsNone(edge["target_name"])
            self.assertEqual(edge["relation"], "requires")
            graph = format_mermaid([edge])
            self.assertIn('node0["Reboot 10% (v1)"]', graph)
            self.assertIn('node1["ce/points (v1)"]', graph)
            self.assertIn("node0 -->|requires| node1", graph)
            self.assertIn("class node1 unresolved", graph)

    def test_build_preserves_prior_index_if_rebuild_is_invalid(self):
        destination = self.root / "mine.sqlite"
        build_index(self.root, destination)
        self.write("records.json", [self.record, self.record])
        with self.assertRaises(sqlite3.IntegrityError):
            build_index(self.root, destination)
        with closing(connect_existing(destination)) as connection:
            self.assertEqual(find_records(connection, game="ce", version="v1"), [self.record])
        self.write("records.json", [{**self.record, "evidence": []}])
        with self.assertRaisesRegex(ValueError, "records.json"):
            build_index(self.root, destination)
        self.assertEqual(list(self.root.glob("*.sqlite")), [destination])

    def test_rejects_inventory_with_mixed_versions(self):
        candidates = [
            {**self.inventory["candidates"][0], "version_id": "v2"},
        ]
        self.write("inventory.json", {**self.inventory, "candidates": candidates})
        with closing(sqlite3.connect(":memory:")) as connection:
            with self.assertRaisesRegex(ValueError, "inventory.json"):
                populate(connection, self.root)


if __name__ == "__main__":
    unittest.main()
