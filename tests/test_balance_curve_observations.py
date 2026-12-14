"""Generic production-curve comparisons require matched time, policy and evidence."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.curve_observations import compare_curve
from balance.model import load_config

ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/"balance/examples/tpt-p11-source-cache-buy-now.json"
OBS=ROOT/"balance/examples/curve-synthetic-checkpoints.json"


class GenericSourceCurveTest(unittest.TestCase):
    def setUp(self):
        self.config=load_config(CONFIG)
        self.reference=load_config(OBS)

    def test_synthetic_curve_matches_6_timestamps_and_18_numeric_checks(self):
        actual=compare_curve(self.config,self.reference)
        self.assertEqual(actual["checkpoints"],6)
        self.assertEqual(actual["compared_numeric_fields"],18)
        self.assertEqual(actual["within_tolerance_fields"],18)
        self.assertEqual(actual["mismatched_numeric_fields"],0)
        self.assertEqual(actual["max_absolute_errors_by_currency"]["balances"]["points"],0)
        self.assertTrue(actual["all_compared_fields_within_tolerance"])
        self.assertFalse(actual["original_source_bytes_sha_verified"])
        self.assertFalse(actual["original_runtime_verified"])
        self.assertFalse(actual["automatic_balance_ready"])

    def test_wrong_source_point_and_rate_are_reported(self):
        ref=deepcopy(self.reference)
        ref["checkpoints"][2]["balances"]["points"]="0.75"
        ref["checkpoints"][3]["rates"]["points"]="2"
        out=compare_curve(self.config,ref)
        self.assertEqual(out["mismatched_numeric_fields"],2)
        self.assertFalse(out["all_compared_fields_within_tolerance"])
        self.assertEqual(out["rows"][2]["comparisons"]["balances"]["points"]["absolute_error"],__import__("decimal").Decimal("0.25"))
        self.assertEqual(out["rows"][3]["comparisons"]["rates"]["points"]["absolute_error"],1)

    def test_mismatched_policy_and_time_phase_are_rejected(self):
        ref=deepcopy(self.reference)
        ref["scenario"]["policy_id"]="different-policy"
        with self.assertRaisesRegex(ValueError,"scenario match"):
            compare_curve(self.config,ref)
        ref=deepcopy(self.reference)
        ref["checkpoints"][1]["phase"]="pre_actions"
        with self.assertRaisesRegex(ValueError,"post_actions_pre_production"):
            compare_curve(self.config,ref)

    def test_future_duplicate_and_half_tick_are_rejected(self):
        for time in ("26","0.03","0"):
            ref=deepcopy(self.reference)
            ref["checkpoints"][1]["seconds"]=time
            with self.subTest(time=time),self.assertRaisesRegex(ValueError,"times"):
                compare_curve(self.config,ref)

    def test_bad_source_and_unknown_currency_or_tolerance_rejected(self):
        ref=deepcopy(self.reference)
        ref["absolute_tolerances"]["balances"]["unregistered"]="0"
        with self.assertRaisesRegex(ValueError,"Unknown model currency"):
            compare_curve(self.config,ref)
        ref=deepcopy(self.reference)
        ref["checkpoints"][0]["rates"]["fish"]="1"
        with self.assertRaisesRegex(ValueError,"Unapproved currency"):
            compare_curve(self.config,ref)
        ref=deepcopy(self.reference)
        ref["absolute_tolerances"]["rates"]["points"]="-1"
        with self.assertRaisesRegex(ValueError,"nonnegative"):
            compare_curve(self.config,ref)

    def test_external_byte_hash_requires_actual_matching_file(self):
        content=b"checkpoint source without trust guarantee\n"
        ref=deepcopy(self.reference)
        ref["source"]={"kind":"external_original_runtime","identifier":"user-declared",
                       "path":"evidence/native.txt","declared_sha256":sha256(content).hexdigest()}
        self.assertFalse(compare_curve(self.config,ref)["original_source_bytes_sha_verified"])
        with tempfile.TemporaryDirectory() as temp:
            evidence=Path(temp)/"evidence"
            evidence.mkdir()
            (evidence/"native.txt").write_bytes(content)
            report=compare_curve(self.config,ref,evidence_root=temp)
            self.assertTrue(report["original_source_bytes_sha_verified"])
            self.assertFalse(report["original_runtime_verified"])
            (evidence/"native.txt").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):
                compare_curve(self.config,ref,evidence_root=temp)
            traversal=deepcopy(ref)
            traversal["source"]["path"]="../outside"
            with self.assertRaisesRegex(ValueError,"relative"):
                compare_curve(self.config,traversal,evidence_root=temp)

    def test_cli_strict_mismatch_option_returns_error(self):
        with tempfile.TemporaryDirectory() as temp:
            bad=deepcopy(self.reference)
            bad["checkpoints"][1]["balances"]["points"]="0.1"
            path=Path(temp)/"bad.json"
            path.write_text(json.dumps(bad),encoding="utf-8")
            cmd=[sys.executable,"-m","balance","compare-curve",str(CONFIG),str(path)]
            loose=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,timeout=30)
            self.assertEqual(loose.returncode,0,loose.stderr)
            self.assertEqual(json.loads(loose.stdout)["mismatched_numeric_fields"],1)
            strict=subprocess.run(cmd+["--require-within-tolerance"],cwd=ROOT,text=True,capture_output=True,timeout=30)
            self.assertNotEqual(strict.returncode,0)
            self.assertIn("exceeds declared absolute tolerance",strict.stderr)


if __name__=="__main__":
    unittest.main()
