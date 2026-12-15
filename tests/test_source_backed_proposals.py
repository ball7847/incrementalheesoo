"""Strict source pins and minimum-change recommendations on a synthetic JS game."""
import hashlib
import json
import tempfile
from copy import deepcopy
from pathlib import Path
import unittest

from balance.source_literals import source_pinned_economy
from balance.source_proposal import source_backed_proposal

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "balance/examples/five-cycle-economy.json"
SPEC = ROOT / "balance/examples/integrated-five-cycle-design.json"
MANIFEST = ROOT / "balance/examples/source-backed-toy-manifest.json"
SOURCE = ROOT / "balance/examples/source-backed-toy-game.js"


class SourceBackedProposalsTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())
        self.spec = json.loads(SPEC.read_text())
        self.manifest = json.loads(MANIFEST.read_text())

    def propose(self, **options):
        return source_backed_proposal(self.config, self.spec, self.manifest,
                                      source_root=ROOT, **options)

    def test_three_source_numbers_are_pinned_but_not_game_certification(self):
        result = source_pinned_economy(self.config, self.manifest, source_root=ROOT)
        self.assertEqual(result["mapped_parameter_count"], 3)
        self.assertEqual(result["source_sha256"], hashlib.sha256(SOURCE.read_bytes()).hexdigest())
        self.assertTrue(result["source_sha256_verified"])
        self.assertFalse(result["complete_game_logic_extracted"])
        self.assertFalse(result["original_runtime_verified"])

    def test_proposal_returns_specific_numbers_and_baseline_times(self):
        result = self.propose(verify_half_step=True)
        self.assertEqual(result["candidate_count"], 4)
        self.assertEqual(result["status"], "qualified_proposal")
        self.assertGreater(result["qualified_candidate_count"], 0)
        proposal = result["selected_proposal"]
        self.assertTrue(proposal["qualified_for_declared_targets"])
        self.assertEqual(len(proposal["changes"]), 2)
        self.assertEqual(result["selected_economy_config"]["currencies"]["coins"]["rate"],
                         proposal["values"]["/currencies/coins/rate"])
        self.assertEqual(len(result["baseline_policy_goals"]["policies"]), 2)
        self.assertIsNotNone(result["selected_cycle_audit"])
        self.assertFalse(result["automatic_balance_ready"])
        self.assertFalse(result["global_optimality_proven"])

    def test_minimize_changes_not_just_goal_error(self):
        result = self.propose()
        qualified = [row for row in result["candidate_rankings"]
                     if row["qualified_for_declared_targets"]]
        self.assertEqual(
            result["selected_proposal"]["total_normalized_change_score"],
            min(row["total_normalized_change_score"] for row in qualified),
        )

    def test_impossible_goals_produce_no_unverified_export(self):
        self.spec["goals"] = {"prestige:ascend#1": "1"}
        self.spec["relative_tolerance"] = "0"
        result = self.propose()
        self.assertEqual(result["status"], "no_qualified_proposal")
        self.assertIsNone(result["selected_economy_config"])
        self.assertIsNone(result["selected_cycle_audit"])

    def test_tampered_bytes_and_stale_baseline_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "source.js").write_text("const BASE_RATE = 99;")
            wrong = deepcopy(self.manifest)
            wrong["source_file"] = "source.js"
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                source_pinned_economy(self.config, wrong, source_root=folder)
        self.config["currencies"]["coins"]["rate"] = "2"
        with self.assertRaisesRegex(ValueError, "disagrees"):
            self.propose()

    def test_computed_source_constant_is_never_guessed(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            data = b"const BASE_RATE = getRate();\n"
            (folder / "dynamic.js").write_bytes(data)
            manifest = {"source_file": "dynamic.js", "sha256": hashlib.sha256(data).hexdigest(),
                        "constants": {"/currencies/coins/rate": "BASE_RATE"},
                        "coverage": "numeric_literals_only"}
            with self.assertRaisesRegex(ValueError, "computed or ambiguous"):
                source_pinned_economy(self.config, manifest, source_root=folder)

    def test_local_nested_literal_is_not_treated_as_top_level_source(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            data = b"function wrapped() {\\n  const BASE_RATE = 1;\\n}\\n"
            (folder / "nested.js").write_bytes(data)
            manifest = {"source_file": "nested.js", "sha256": hashlib.sha256(data).hexdigest(),
                        "constants": {"/currencies/coins/rate": "BASE_RATE"},
                        "coverage": "numeric_literals_only"}
            with self.assertRaisesRegex(ValueError, "missing, computed or ambiguous"):
                source_pinned_economy(self.config, manifest, source_root=folder)

    def test_unmapped_variable_and_path_traversal_rejected(self):
        self.spec["variations"]["/boost_by_balance/shards/coins"] = ["0.1", "0.5", 2]
        self.manifest["constants"].pop("/boost_by_balance/shards/coins")
        with self.assertRaisesRegex(ValueError, "pinned"):
            self.propose()
        manifest = deepcopy(self.manifest)
        manifest["source_file"] = "../outside.js"
        with self.assertRaises(ValueError):
            source_pinned_economy(self.config, manifest,
                                  source_root=ROOT / "balance/examples")

    def test_source_model_and_spec_are_unchanged(self):
        before = [deepcopy(obj) for obj in (self.config, self.spec, self.manifest)]
        self.propose()
        self.assertEqual([self.config, self.spec, self.manifest], before)

    def test_policy_scope_and_tick_budget(self):
        self.spec["policies"] = [{"name": "only", "mode": "idle", "priority": []}]
        with self.assertRaises(ValueError):
            self.propose()
        self.spec = json.loads(SPEC.read_text())
        with self.assertRaises(ValueError):
            self.propose(max_total_ticks=10)


if __name__ == "__main__":
    unittest.main()
