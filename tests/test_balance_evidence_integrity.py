"""Explicit evidence-file byte verification does not prove original game runtime."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from balance.model import load_config
from balance.observations import compare_observations

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "balance/examples/observation-contract-economy.json"
REFERENCE = ROOT / "balance/examples/observation-contract-reference.json"


class EvidenceIntegrityTest(unittest.TestCase):
    def setUp(self):
        self.config = load_config(CONFIG)
        self.reference = load_config(REFERENCE)

    def external(self, content):
        obs = deepcopy(self.reference)
        obs["source"] = {
            "kind": "external_original_runtime",
            "identifier": "declared-original-source",
            "path": "frozen/trace.json",
            "declared_sha256": sha256(content).hexdigest(),
        }
        return obs

    def test_verified_bytes_still_do_not_certify_original_game(self):
        data = b'{"test":"declared observation bytes"}\n'
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "frozen").mkdir()
            (root / "frozen/trace.json").write_bytes(data)
            report = compare_observations(self.config, self.external(data), evidence_root=root)
            self.assertTrue(report["external_source_sha_verified"])
            self.assertFalse(report["original_runtime_verified"])
            self.assertFalse(report["automatic_balance_ready"])

    def test_hash_mismatch_is_explicit_failure(self):
        data = b"original evidence"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "frozen").mkdir()
            (root / "frozen/trace.json").write_bytes(b"not same source bytes")
            with self.assertRaisesRegex(ValueError, "SHA-256 does not match"):
                compare_observations(self.config, self.external(data), evidence_root=root)

    def test_path_traversal_and_synthetic_bypass_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            case = self.external(b"hello")
            case["source"]["path"] = "../outside.txt"
            with self.assertRaisesRegex(ValueError, "relative"):
                compare_observations(self.config, case, evidence_root=root)
            with self.assertRaisesRegex(ValueError, "requires external"):
                compare_observations(self.config, self.reference, evidence_root=root)

    def test_cli_reads_declared_evidence_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "frozen").mkdir()
            data = b"documented user-supplied fixture"
            (root / "frozen/trace.json").write_bytes(data)
            reference = root / "reference.json"
            reference.write_text(json.dumps(self.external(data)), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "balance", "compare-observations",
                 str(CONFIG), str(reference), "--verify-evidence-root", str(root)],
                cwd=ROOT, text=True, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = json.loads(result.stdout)
            self.assertTrue(output["external_source_sha_verified"])
            self.assertFalse(output["original_runtime_verified"])


if __name__ == "__main__":
    unittest.main()
