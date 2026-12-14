"""Source-pinned contrast regression; no new native runtime execution."""
from decimal import Decimal
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth-models/tpt_ui_vm_boundary_contrast.py"
spec = importlib.util.spec_from_file_location("tpt_ui_vm_boundary_contrast", SCRIPT)
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


class OriginalTPTClockBoundaryTest(unittest.TestCase):
    def test_frozen_50ms_original_ui_vs_partial_vm(self):
        result = source.calculate()
        self.assertEqual([item["UI_minus_partial_VM_seconds"] for item in result["ui_vs_partial_vm"]],
                         [Decimal("0.05"), Decimal("0.05")])
        self.assertEqual([item["original_vue_UI_second_reset_seconds"] for item in result["ui_vs_partial_vm"]],
                         [Decimal("10.05"), Decimal("12.05")])
        self.assertEqual([item["previous_partial_source_VM_second_reset_seconds"] for item in result["ui_vs_partial_vm"]],
                         [Decimal(10), Decimal(12)])
        self.assertEqual(result["isolated_decimal_50ms_first_threshold_seconds"], Decimal(10))
        self.assertGreater(Decimal(result["isolated_decimal_50ms_boundary_balance"]), Decimal(10))
        self.assertFalse(result["root_cause_proven"])
        self.assertFalse(result["new_original_execution"])

    def test_right_censor_does_not_claim_second_reset(self):
        result = source.calculate()
        self.assertIsNone(result["no_p11"]["second_reset"])
        self.assertEqual(result["no_p11"]["observed_until_seconds"], Decimal(25))
        self.assertFalse(result["automatic_balance_ready"])

    def test_cli_recomputes_pinned_files(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "--check"],
                             cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('"root_cause_proven": false', run.stdout)


if __name__ == "__main__":
    unittest.main()
