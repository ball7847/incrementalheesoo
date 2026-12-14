"""Shark original first and second Prestige observations: M2 only."""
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
SCRIPT = ROOT / "growth-models/shark_to_balance_observations.py"
spec = importlib.util.spec_from_file_location("shark_to_balance_observations", SCRIPT)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class SharkOriginalObservationAdapterTest(unittest.TestCase):
    def test_both_original_second_prestige_ui_times(self):
        expected = {
            "buy-p1": ("8492.9", "2105.8", "6387.2"),
            "save-shard": ("12774.3", "6387.2", None),
        }
        for policy, (second, cycle, bought) in expected.items():
            with self.subTest(policy=policy):
                result = adapter.reference_for(policy)
                observations = {row["label"]: row for row in result["observations"]}
                self.assertEqual(observations["prestige:shark#1"]["seconds"], "6387.1")
                self.assertEqual(observations["prestige:shark#2"]["seconds"], second)
                self.assertEqual(observations["cycle:shark#1"]["seconds"], cycle)
                self.assertEqual(result["adapter_metadata"]["original_evidence_level"], "M2")
                self.assertFalse(result["adapter_metadata"]["original_browser_reexecuted_by_adapter"])
                self.assertFalse(result["adapter_metadata"]["comparison_model_calibrated_or_verified"])
                if bought is None:
                    self.assertEqual(observations["purchase:p1#1"]["status"], "right_censored")
                    self.assertEqual(observations["purchase:p1#1"]["observed_until_seconds"], second)
                else:
                    self.assertEqual(observations["purchase:p1#1"]["seconds"], bought)

    def test_ready_and_actual_ui_reset_are_separate(self):
        buy = adapter.reference_for("buy-p1")["adapter_metadata"]
        save = adapter.reference_for("save-shard")["adapter_metadata"]
        self.assertEqual(Decimal(buy["second_prestige_ready_since_first_reset_seconds"]), Decimal("2105.7"))
        self.assertEqual(Decimal(buy["second_prestige_UI_reset_since_first_reset_seconds"]), Decimal("2105.8"))
        self.assertEqual(Decimal(save["second_prestige_ready_since_first_reset_seconds"]), Decimal("6387.1"))
        self.assertEqual(Decimal(save["second_prestige_UI_reset_since_first_reset_seconds"]), Decimal("6387.2"))

    def test_sha_declares_exact_frozen_source_bytes(self):
        result = adapter.reference_for("save-shard")
        self.assertEqual(result["source"]["declared_sha256"], sha256((ROOT / adapter.SOURCE).read_bytes()).hexdigest())
        self.assertEqual(result["source"]["pinned_source_commit"], adapter.PIN)
        self.assertFalse(result["adapter_metadata"]["automatic_balance_ready"])

    def test_tampered_source_data_fails_cross_check(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "games/shark").mkdir(parents=True)
            data = json.loads((ROOT / adapter.SOURCE).read_text(encoding="utf-8"))
            data["policies"][1]["secondReadySinceFirstReset"] = 1
            (root / adapter.SOURCE).write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ready-vs-UI"):
                adapter.reference_for("buy-p1", root=root)

    def test_cli_json_and_invalid_policy(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "--policy", "save-shard"],
                             cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(Decimal(result["observations"][2]["seconds"]), Decimal("6387.2"))
        with self.assertRaisesRegex(ValueError, "Unknown Shark original policy"):
            adapter.reference_for("made-up")


if __name__ == "__main__":
    unittest.main()
