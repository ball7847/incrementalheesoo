"""Three independent actual Shark source policy frontier regression."""
from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location(
    "shark_third_three_policy_frontier",
    ROOT/"growth-models/shark_third_three_policy_frontier.py")
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class SharkThreePolicyOriginalFrontierTests(unittest.TestCase):
    def test_distinct_third_reset_times_rewards_and_pareto(self):
        r=MOD.analyze()
        self.assertEqual(r["observed_policy_count"],3)
        self.assertEqual(r["nondominated_policy_names"],["buy-p1","save-shard"])
        self.assertEqual(r["dominated_by"]["buy-after-second"],["buy-p1"])
        rows={row["policy"]:row for row in r["policies"]}
        self.assertEqual([row["third_UI_game_seconds"] for row in r["policies"]],
                         [Decimal("10598.7"),Decimal("14880.1"),Decimal("19161.5")])
        self.assertEqual([row["liquid_shards_after_third"] for row in r["policies"]],
                         [Decimal(2),Decimal(2),Decimal(3)])
        self.assertEqual([row["third_cycle_game_seconds"] for row in r["policies"]],
                         [Decimal("2105.8"),Decimal("2105.8"),Decimal("6387.2")])
        self.assertEqual(r["early_vs_delayed_third_UI_game_seconds_saved"],Decimal("4281.4"))
        self.assertEqual(r["early_vs_delayed_liquid_shard_difference"],0)
        self.assertFalse(r["source_original_browser_evidence_verified"])
        self.assertFalse(r["global_policy_optimality_proven"])
        self.assertFalse(r["automatic_balance_ready"])
        self.assertTrue(all(len(row["original_json_sha256"])==64 for row in rows.values()))

    def test_source_byte_verification_rejects_any_three_forged_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            files={}
            for policy in ("buy-p1","buy-after-second","save-shard"):
                p=Path(tmp)/(policy+".json")
                p.write_text(json.dumps({"not_the_original":policy}),encoding="utf-8")
                files[policy]=p
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                MOD.analyze(source_files=files)
            with self.assertRaisesRegex(ValueError,"all three"):
                MOD.analyze(source_files={"buy-p1":files["buy-p1"]})

    def test_source_pin_and_delayed_purchase_counts_reject_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"growth-models").mkdir(parents=True)
            for fname in [
                "shark-third-native-two-policy-results-20261214.json",
                "shark-delayed-p1-original-third-source-20261215.json"]:
                (root/"growth-models"/fname).write_bytes((ROOT/"growth-models"/fname).read_bytes())
            altered=root/"growth-models/shark-delayed-p1-original-third-source-20261215.json"
            data=json.loads(altered.read_text())
            data["third_regular_purchases"]["su-p1-cost"]=0
            altered.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,"purchased once"):
                MOD.analyze(root=root)
            data["third_regular_purchases"]["su-p1-cost"]=1
            data["third_UI_prestige_game_seconds"]="14"
            altered.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,"source times"):
                MOD.analyze(root=root)


if __name__=="__main__":
    unittest.main()
