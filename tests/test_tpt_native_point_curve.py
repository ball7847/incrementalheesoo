"""Tests for provenance checks, frozen native metrics and curve mismatch detection."""
import importlib.util
import json
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from balance.experiments import configured_run
from balance.model import load_config

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"growth-models/tpt_native_point_curve_compare.py"
SPEC=importlib.util.spec_from_file_location("tpt_native_point_curve_compare",SCRIPT)
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
FROZEN=ROOT/"growth-models/tpt-original-point-curve-evidence-20261214.json"


def synthetic_trace():
    """Synthetic-only fixture generated from the model, not original game data."""
    policies=[]
    times=[Decimal(v) for v in ("0","0.05","0.5","1","2","3","5","9.95","10","10.05","12","12.05","25")]
    for name,second,bought in [
        ("buy-now","10.05",0),("buy-at2","12.05",2),("no-p11",None,None)
    ]:
        config=load_config(ROOT/f"balance/examples/tpt-p11-source-cache-{name}.json")
        run=configured_run(config,record_samples=True)
        src=[]
        for sample in run["samples"]:
            t=sample["time"]
            if t not in times or (second is not None and t>Decimal(second)):
                continue
            own=any(event["type"]=="purchase" and event["id"]=="p11" and event["time"]<=t
                    for event in run["events"])
            src.append({
                "seconds":float(t),"points":str(sample["balances"]["points"]),
                "rate":str(sample["rates"]["points"]),
                "p_points":str(sample["balances"]["p_points"]),
                "p11":own,"phase":"after-actions",
            })
        policies.append({"policy":name,"purchased":bought,
                         "clicked":float(second) if second else None,"samples":src})
    return {
        "game_id":"tpt","version_id":"1.3.1","source_commit":MOD.PIN,
        "original_source_Vue_UI_executed":True,"original_source_reexecuted":True,
        "automatic_balance_ready":False,"policies":policies,
    }


class OriginalCurveComparisonTests(unittest.TestCase):
    def test_pinned_archive_statistics_and_source_scope(self):
        item=json.loads(FROZEN.read_text())
        self.assertEqual(item["total_checkpoints"],87)
        self.assertEqual(sum(x["checkpoints"] for x in item["policies"]),87)
        self.assertEqual(item["source_commit"],MOD.PIN)
        self.assertEqual(len(item["source_trace_sha256"]),64)
        self.assertEqual([row["max_absolute_points_error"] for row in item["policies"]],
                         ["2e-14","2e-14","0"])
        self.assertFalse(item["full_game_verified"])
        self.assertFalse(item["automatic_balance_ready"])

    def test_model_generated_synthetic_fixture_for_comparator_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"synthetic.json"
            path.write_text(json.dumps(synthetic_trace()),encoding="utf-8")
            result=MOD.analyze(path)
            self.assertGreaterEqual(result["total_checkpoints"],30)
            self.assertTrue(all(entry["max_absolute_points_error"]==0
                                for entry in result["models"]))
            self.assertFalse(result["automatic_balance_ready"])

    def test_one_wrong_balance_checkpoint_fails(self):
        fixture=synthetic_trace()
        fixture["policies"][0]["samples"][1]["points"]="999"
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"tampered.json"
            path.write_text(json.dumps(fixture),encoding="utf-8")
            with self.assertRaisesRegex(AssertionError,"diverged"):
                MOD.analyze(path)

    def test_wrong_source_commit_or_policy_registry_fails(self):
        for mode in ["commit","policy"]:
            fixture=synthetic_trace()
            if mode=="commit":fixture["source_commit"]="not-source-pinned"
            else:fixture["policies"][0]["policy"]="unknown"
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/"invalid.json"
                path.write_text(json.dumps(fixture),encoding="utf-8")
                with self.assertRaises(ValueError):
                    MOD.analyze(path)


if __name__=="__main__":
    unittest.main()
