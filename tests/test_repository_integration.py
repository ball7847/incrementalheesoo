import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RepositoryIntegrationTest(unittest.TestCase):
    def test_canonical_records_resolve_and_match_known_deployment_hashes(self):
        audit = subprocess.run(
            [sys.executable, "database/query.py", "audit"], cwd=ROOT,
            check=True, stdout=subprocess.PIPE, text=True,
        )
        games = json.loads(audit.stdout)
        self.assertEqual({game["game_id"] for game in games}, {"ce", "tpt", "dd", "shark", "imr", "ad"})
        deployment = {
            row["url"]: row["sha256"]
            for row in json.loads((ROOT / "sources/deployment-evidence.json").read_text())
        }
        for game in games:
            with self.subTest(game=game["game_id"]):
                self.assertTrue(game["inventories"])
                self.assertTrue(game["versions"])
                for version in game["versions"]:
                    self.assertGreater(version["by_kind"].get("formula", 0), 0)
                    self.assertFalse(version["unresolved_relationships"])
                records = json.loads((ROOT / "games" / game["game_id"] / "records.json").read_text())
                for record in records:
                    for evidence in record["evidence"]:
                        url = evidence["url"].split("#")[0]
                        if url in deployment and "sha256" in evidence:
                            self.assertEqual(evidence["sha256"], deployment[url], url)

    def test_design_patterns_reference_existing_analyses(self):
        patterns = json.loads((ROOT / "design-patterns/patterns.json").read_text())
        self.assertEqual(len({pattern["id"] for pattern in patterns}), len(patterns))
        for pattern in patterns:
            with self.subTest(pattern=pattern["id"]):
                if "evidence_path" in pattern:
                    self.assertTrue((ROOT / pattern["evidence_path"]).is_file())
                if "evidence_id" in pattern:
                    records = json.loads((ROOT / "games" / pattern["game_id"] / "records.json").read_text())
                    self.assertIn(pattern["evidence_id"], {record["id"] for record in records})

    def test_main_document_paths(self):
        for name in ("README.md", "PROGRESS.md", "HANDOVER.md", "ROADMAP.md", "reports/phase-02.md"):
            file = ROOT / name
            for reference in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                path = reference.split("#")[0]
                if path and "://" not in path:
                    self.assertTrue((file.parent / path).is_file(), f"{name}: {path}")


if __name__ == "__main__":
    unittest.main()
