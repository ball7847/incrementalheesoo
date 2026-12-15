"""Five original Calculator Evolution CPU/Base DOM shop sources."""
import importlib.util
import json
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"growth-models/ce_original_shop_policy_analysis.py"
SPEC=importlib.util.spec_from_file_location("ce_original_shop_policy_analysis",SCRIPT)
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class OriginalCEShopInvestments(unittest.TestCase):
    def test_source_browser_5_policy_original_to_partial_vm_comparison(self):
        result=MOD.analyze()
        self.assertEqual(result["policy_count"],5)
        self.assertEqual(result["source_original_shop_purchase_timings_equal_partial_VM_count"],5)
        self.assertEqual(result["observation_seconds"],Decimal("239.976"))
        self.assertEqual(result["cpu_first_vs_base_first_final_money_delta"],Decimal("0.0300069"))
        self.assertEqual(result["cpu_only_vs_no_buy_final_money_delta"],Decimal("0.2113234"))
        self.assertEqual(result["base_only_vs_no_buy_final_money_delta"],Decimal("-0.0300000"))
        self.assertEqual(result["cpu_only_vs_no_buy_final_money_rate_ratio"],Decimal(2))
        self.assertFalse(result["source_original_browser_json_bytes_verified"])
        self.assertFalse(result["automatic_balance_ready"])
        self.assertFalse(result["global_strategy_optimality_proven"])

    def test_source_artifact_metadata_registry_has_distinct_sha(self):
        data=json.loads((ROOT/"growth-models/ce-original-five-shop-policy-evidence-20261215.json").read_text())
        self.assertEqual(data["original_files_sha256_checked"],13)
        self.assertEqual(data["original_browser_policies_verified"],5)
        self.assertEqual(sum(x["checkpoints"] for x in data["policies"]),245)
        self.assertEqual(len({x["source_json_sha256"] for x in data["policies"]}),5)

    def test_requires_all_five_binary_source_files_for_verification(self):
        with self.assertRaisesRegex(ValueError,"Five independently"):
            MOD.analyze(source_files={"cpu-first":Path("fake")})
        with tempfile.TemporaryDirectory() as tmp:
            files={}
            for policy in MOD.IDS:
                path=Path(tmp)/(policy+".json")
                path.write_text(json.dumps({"synthetic":True}),encoding="utf-8")
                files[policy]=path
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                MOD.analyze(source_files=files)

    def test_forged_money_balance_and_negative_source_metric_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"growth-models").mkdir()
            (root/"games/ce").mkdir(parents=True)
            for relative in ["growth-models/ce-original-five-shop-policy-evidence-20261215.json",
                             "games/ce/cpu-base-purchase-order-samples.json"]:
                (root/relative).write_bytes((ROOT/relative).read_bytes())
            meta_file=root/"growth-models/ce-original-five-shop-policy-evidence-20261215.json"
            meta=json.loads(meta_file.read_text())
            meta["policies"][0]["money"]="0.00"
            meta_file.write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError,"browser money"):
                MOD.analyze(root=root)
        for bad in ["NaN","Infinity","-1"]:
            with self.assertRaises(ValueError):
                MOD.n(bad)


if __name__=="__main__":
    unittest.main()
