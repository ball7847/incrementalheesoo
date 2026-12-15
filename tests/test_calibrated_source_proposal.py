"""Source-literal proposals must be blocked on baseline numeric curve disagreement."""
import json
import tempfile
import hashlib
import unittest
from copy import deepcopy
from pathlib import Path

from balance.calibrated_proposal import calibrated_source_proposal

ROOT = Path(__file__).resolve().parents[1]


class CalibratedProposalTests(unittest.TestCase):
    def setUp(self):
        folder = ROOT / "balance/examples"
        self.config = json.loads((folder / "source-backed-calibrated-economy.json").read_text())
        self.spec = json.loads((folder / "integrated-five-cycle-design.json").read_text())
        self.manifest = json.loads((folder / "source-backed-toy-manifest.json").read_text())
        self.observed = json.loads((folder / "source-backed-calibration-checkpoints.json").read_text())

    def check(self, **kwargs):
        return calibrated_source_proposal(self.config, self.spec, self.manifest,
                                          self.observed, source_root=ROOT, **kwargs)

    def test_matching_declared_baseline_allows_numeric_recommendation(self):
        result = self.check(verify_half_step=True)
        self.assertEqual(result["status"], "qualified_proposal_after_baseline_curve_check")
        compare = result["baseline_curve_comparison"]
        self.assertEqual(compare["checkpoints"], 5)
        self.assertEqual(compare["compared_numeric_fields"], 15)
        self.assertEqual(compare["mismatched_numeric_fields"], 0)
        self.assertIsNotNone(result["selected_economy_config"])
        self.assertIsNotNone(result["proposal"]["selected_proposal"])
        self.assertFalse(result["original_runtime_verified"])
        self.assertFalse(result["source_observation_origin_independently_proven"])

    def test_wrong_declared_balance_blocks_all_numeric_proposals(self):
        self.observed["checkpoints"][2]["balances"]["coins"] = "1.6"
        result = self.check()
        self.assertEqual(result["status"], "blocked_baseline_curve_mismatch")
        self.assertEqual(result["baseline_curve_comparison"]["mismatched_numeric_fields"], 1)
        self.assertIsNone(result["proposal"])
        self.assertIsNone(result["selected_economy_config"])

    def test_wrong_declared_rate_blocks_instead_of_making_fixes(self):
        self.observed["checkpoints"][1]["rates"]["coins"] = "1.6"
        result = self.check()
        self.assertEqual(result["status"], "blocked_baseline_curve_mismatch")
        self.assertEqual(result["baseline_curve_comparison"]["mismatched_numeric_fields"], 1)

    def test_wrong_start_policy_and_time_grid_raise(self):
        self.observed["scenario"]["policy_id"] = "different-user-actions"
        with self.assertRaises(ValueError):
            self.check()
        self.observed["scenario"]["policy_id"] = "priority-auto-ascend"
        self.observed["checkpoints"][1]["seconds"] = "10.5"
        with self.assertRaises(ValueError):
            self.check()

    def test_external_data_must_supply_byte_verified_evidence(self):
        self.observed["source"] = {
            "kind": "external_original_runtime",
            "identifier": "declared-file-not-certified-original",
            "path": "curve.json",
            "declared_sha256": "0" * 64,
        }
        with self.assertRaisesRegex(ValueError, "evidence root"):
            self.check()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "curve.json"
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                self.check(evidence_root=Path(temp))

    def test_matching_declared_baseline_but_impossible_targets(self):
        self.spec["goals"] = {"prestige:ascend#1": "1"}
        self.spec["relative_tolerance"] = "0"
        result = self.check()
        self.assertEqual(result["status"], "baseline_curve_matched_but_no_qualified_proposal")
        self.assertTrue(result["baseline_curve_comparison"]["all_compared_fields_within_tolerance"])
        self.assertIsNone(result["selected_economy_config"])

    def test_inputs_remain_unchanged(self):
        snapshot = deepcopy((self.config, self.spec, self.manifest, self.observed))
        self.check()
        self.assertEqual((self.config, self.spec, self.manifest, self.observed), snapshot)


if __name__ == "__main__":
    unittest.main()
