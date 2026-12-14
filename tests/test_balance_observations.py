"""Observation comparison must retain censoring, scope and provenance limits."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import json
import subprocess
import sys
import unittest

from balance.model import load_config
from balance.observations import compare_observations

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "balance/examples/observation-contract-economy.json"
REFERENCE = ROOT / "balance/examples/observation-contract-reference.json"


class ObservationsComparisonTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(CONFIG)
        self.reference = load_config(REFERENCE)

    def test_exact_and_tolerated_matches_and_censoring(self):
        before = deepcopy(self.config)
        output = compare_observations(self.config, self.reference)
        self.assertEqual(self.config, before)
        self.assertEqual(output["observed_count"], 2)
        self.assertEqual(output["within_tolerance_count"], 2)
        self.assertEqual(output["time_mismatch_count"], 0)
        self.assertFalse(output["reference_coverage_complete"])
        early, late, censored = output["rows"]
        self.assertEqual(early["model_seconds"], Decimal(3))
        self.assertEqual(early["outcome"], "within_tolerance")
        self.assertEqual(late["model_minus_reference_seconds"], Decimal(-1))
        self.assertEqual(late["absolute_error_seconds"], Decimal(1))
        self.assertEqual(censored["outcome"], "censor_compatible_unverified")
        self.assertIsNone(censored["model_seconds"])
        self.assertFalse(output["external_source_sha_verified"])
        self.assertFalse(output["original_runtime_verified"])
        self.assertFalse(output["automatic_balance_ready"])
        self.assertEqual(len(output["model_config_sha256"]), 64)

    def test_wrong_time_and_undetected_model_event_are_separate(self):
        ref = deepcopy(self.reference)
        ref["observations"] = [
            {"label": "early", "status": "observed", "seconds": "2", "tolerance_seconds": "0"},
            {"label": "never", "status": "observed", "seconds": "9", "tolerance_seconds": "0"},
        ]
        output = compare_observations(self.config, ref)
        self.assertEqual(output["time_mismatch_count"], 1)
        self.assertEqual(output["model_missing_count"], 1)
        self.assertEqual(output["rows"][0]["model_minus_reference_seconds"], Decimal(1))
        self.assertEqual(output["rows"][1]["outcome"], "model_not_observed")
        self.assertIsNone(output["rows"][1]["absolute_error_seconds"])

    def test_censored_conflict_not_mistaken_for_match(self):
        ref = deepcopy(self.reference)
        ref["observations"] = [
            {"label": "early", "status": "right_censored", "observed_until_seconds": "3"}
        ]
        output = compare_observations(self.config, ref)
        self.assertEqual(output["rows"][0]["outcome"], "censor_conflict")
        self.assertEqual(output["censor_conflict_count"], 1)
        self.assertFalse(output["all_observed_rows_within_tolerance"])

    def test_declared_policy_start_and_units_must_match(self):
        for field, changed in [("initial_state_id", "mid-game"),
                               ("policy_id", "rapid-buy"),
                               ("time_unit", "wall_seconds")]:
            with self.subTest(field=field):
                ref = deepcopy(self.reference)
                ref["scenario"][field] = changed
                with self.assertRaisesRegex(ValueError, "contract disagrees"):
                    compare_observations(self.config, ref)
        ref = deepcopy(self.reference)
        del ref["scenario"]["policy_id"]
        with self.assertRaisesRegex(ValueError, "explicit comparison scenario"):
            compare_observations(self.config, ref)

    def test_external_source_claim_requires_metadata_but_not_attested(self):
        ref = deepcopy(self.reference)
        ref["source"] = {"kind": "external_original_runtime", "identifier": "original-browser"}
        with self.assertRaisesRegex(ValueError, "declared hash"):
            compare_observations(self.config, ref)
        ref["source"].update({"path": "games/source/frozen.json", "declared_sha256": "a" * 64})
        result = compare_observations(self.config, ref)
        self.assertFalse(result["external_source_sha_verified"])
        self.assertFalse(result["original_runtime_verified"])

    def test_invalid_or_duplicate_events_are_rejected(self):
        ref = deepcopy(self.reference)
        ref["observations"].append(ref["observations"][0])
        with self.assertRaisesRegex(ValueError, "unique"):
            compare_observations(self.config, ref)
        ref = deepcopy(self.reference)
        ref["observations"][0]["seconds"] = "-1"
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            compare_observations(self.config, ref)

    def test_cli_output_is_json_with_numeric_errors(self):
        result = subprocess.run(
            [sys.executable, "-m", "balance", "compare-observations", str(CONFIG), str(REFERENCE)],
            cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(Decimal(payload["rows"][1]["absolute_error_seconds"]), Decimal(1))
        self.assertEqual(payload["rows"][2]["outcome"], "censor_compatible_unverified")


if __name__ == "__main__":
    unittest.main()
