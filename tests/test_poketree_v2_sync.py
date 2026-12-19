"""Guard review-only PokeTree v2 reference synchronization against PR churn."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

SCRIPT=Path(__file__).resolve().parents[1]/"integrations/poketree/prepare-v2-sync.py"
spec=importlib.util.spec_from_file_location("prepare_v2_sync",SCRIPT)
sync=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def source(commit="a"*40):
    return {
        "schema":"poketree-snapshot-v2-audit",
        "status":"research-only-not-python-parity",
        "source":{"repository":"ball7847/poketreeincremental","commit":commit,
                  "sha256":{"game.js":"0"*64}},
        "saveVersion":6,"balance":{"tree":{"baseCost":"10"}},
        "species":[{"id":"rattata"}],"effects":{"rattata":{"kind":"increase","value":.1}}
    }


class SnapshotSafety(unittest.TestCase):
    def test_bootstrap_and_metadata_noop(self):
        with TemporaryDirectory() as root:
            base=Path(root)
            audit, tracked, candidate=(base/x for x in ("audit.json","reference.json","candidate.json"))
            audit.write_text(json.dumps(source()),encoding="utf-8")
            first=sync.plan(audit,tracked,candidate)
            self.assertTrue(first["changed"])
            tracked.write_text(candidate.read_text(encoding="utf-8"),encoding="utf-8")
            candidate.unlink()
            audit.write_text(json.dumps(source("b"*40)),encoding="utf-8")
            second=sync.plan(audit,tracked,candidate)
            self.assertFalse(second["changed"])
            self.assertFalse(candidate.exists(),"SHA-only change must not create PR candidate")

    def test_supported_balance_change_creates_review_candidate(self):
        with TemporaryDirectory() as root:
            base=Path(root)
            audit, tracked, candidate=(base/x for x in ("audit.json","reference.json","candidate.json"))
            old=source()
            tracked.write_text(json.dumps({"schema":"poketree-rules-v2",
                 "source":old["source"],**sync.semantic(old)}),encoding="utf-8")
            new=source("b"*40)
            new["balance"]["tree"]["baseCost"]="20"
            audit.write_text(json.dumps(new),encoding="utf-8")
            result=sync.plan(audit,tracked,candidate)
            self.assertTrue(result["changed"])
            self.assertEqual(json.loads(candidate.read_text(encoding="utf-8"))["balance"]["tree"]["baseCost"],"20")

    def test_rejects_unsupported_schema(self):
        with TemporaryDirectory() as root:
            base=Path(root)
            audit, tracked, candidate=(base/x for x in ("audit.json","reference.json","candidate.json"))
            bad=source();bad["schema"]="unsupported"
            audit.write_text(json.dumps(bad),encoding="utf-8")
            with self.assertRaises(ValueError):
                sync.plan(audit,tracked,candidate)


if __name__=="__main__":
    unittest.main()
