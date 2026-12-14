"""Pinned TPT original browser evidence -> timing observation, never new native execution."""
from decimal import Decimal
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth-models/tpt_to_balance_observations.py"
spec = importlib.util.spec_from_file_location("tpt_to_balance_observations", SCRIPT)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class TPTSourceObservationAdapterTest(unittest.TestCase):
    def test_original_two_ui_paths_are_preserved(self):
        expected = {"buy-now": ("0", "10.05"), "buy-at2": ("2", "12.05")}
        for policy, (purchase, second) in expected.items():
            with self.subTest(policy=policy):
                data = adapter.reference_for(policy)
                self.assertEqual(data["scenario"]["policy_id"], "tpt-original-ui-" + policy)
                self.assertEqual(data["observations"][0]["seconds"], "0")
                self.assertEqual(data["observations"][1]["seconds"], purchase)
                self.assertEqual(data["observations"][2]["seconds"], second)
                self.assertEqual(data["observations"][3]["seconds"], second)
                self.assertEqual(data["observations"][3]["label"], "cycle:p#1")
                self.assertFalse(data["adapter_metadata"]["original_browser_reexecuted_by_adapter"])
                self.assertFalse(data["adapter_metadata"]["comparison_model_calibrated_or_verified"])
                self.assertFalse(data["adapter_metadata"]["automatic_balance_ready"])

    def test_source_no_p11_remains_right_censored_not_observed(self):
        data = adapter.reference_for("no-p11")
        self.assertEqual(data["observations"][0]["status"], "observed")
        for record in data["observations"][1:]:
            self.assertEqual(record["status"], "right_censored")
            self.assertEqual(record["observed_until_seconds"], "25")
            self.assertNotIn("seconds", record)

    def test_source_bytes_hash_matches_actual_frozen_file(self):
        data = adapter.reference_for("buy-now")
        raw = (ROOT / adapter.SOURCE).read_bytes()
        self.assertEqual(data["source"]["declared_sha256"], sha256(raw).hexdigest())
        self.assertEqual(data["source"]["pinned_source_commit"], adapter.PIN)
        self.assertFalse(data["adapter_metadata"]["original_deployed_index_html_byte_equal"])

    def test_source_policy_regression_rejects_disagreement(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "games/tpt").mkdir(parents=True)
            (root / "growth-models").mkdir()
            raw = json.loads((ROOT / adapter.SOURCE).read_text(encoding="utf-8"))
            verified = (ROOT / adapter.EVIDENCE).read_text(encoding="utf-8")
            (root / adapter.EVIDENCE).write_text(verified, encoding="utf-8")
            raw["policies"][0]["secondClickedAt"] = 9
            (root / adapter.SOURCE).write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "disagreement|conflict|readyAt"):
                adapter.reference_for("buy-now", root=root)

    def test_cli_output_and_unknown_policy(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--policy", "buy-at2"],
                                cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(Decimal(data["observations"][2]["seconds"]), Decimal("12.05"))
        with self.assertRaisesRegex(ValueError, "Unknown fixed TPT policy"):
            adapter.reference_for("not-a-source-policy")


if __name__ == "__main__":
    unittest.main()
