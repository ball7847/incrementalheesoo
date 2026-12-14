"""Third Prestige analysis tests use synthetic-only fixtures, not mined new timings."""
from copy import deepcopy
from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"growth-models/shark_third_native_policy_analysis.py"
SPEC=importlib.util.spec_from_file_location("shark_third_native_policy_analysis",SCRIPT)
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def fake_source(policy,third):
    second={"buy-p1":8492.9,"save-shard":12774.3}[policy]
    elapsed=Decimal(str(third))-Decimal(str(second)) if third is not None else None
    return {
        "game_id":"shark","version_id":MOD.PIN,"source_sha256_files_checked":56,
        "original_first_second_reverified":True,
        "third_prestige_horizon_after_second_seconds":7200,
        "normal_human_play_verified":False,"automatic_balance_ready":False,
        "model_level":"M2","policies":[{
            "policy":policy,"firstReset":6387.1,"secondReset":second,
            "thirdReset":third,
            "thirdReadySinceSecondReset":float(elapsed-Decimal("0.1")) if third is not None else None,
            "thirdPrestigeMissingReason":None if third is not None else "not_observed_within_7200_post_second_reset_game_seconds",
            "thirdUI":{
                "before":{"times":2,"lifetimeShards":"2"},
                "after":{"times":3,"lifetimeShards":"3"},
            } if third is not None else None,
            "thirdCheckpoints":[],"actions":{"third":{"shark-button":19}},
            "final":{"times":3 if third is not None else 2},
        }]
    }


class SharkOriginalThirdAnalysisTest(unittest.TestCase):
    def cases(self,third_buy,third_save):
        stack=tempfile.TemporaryDirectory()
        root=Path(stack.name)
        paths=[]
        for policy,third in [("buy-p1",third_buy),("save-shard",third_save)]:
            file=root/(policy+".json")
            file.write_text(json.dumps(fake_source(policy,third)),encoding="utf-8")
            paths.append(file)
        return stack,paths

    def test_pinned_original_buy_p1_third_ui_is_independently_grounded(self):
        actual=json.loads((ROOT/"growth-models/shark-third-buy-p1-source-20261214.json").read_text())
        self.assertEqual(actual["version_id"],MOD.PIN)
        self.assertEqual(actual["source_files_sha256_checked"],56)
        self.assertEqual(Decimal(actual["third_prestige_UI_seconds"])-
                         Decimal(actual["second_prestige_UI_seconds"]),
                         Decimal(actual["third_cycle_elapsed_seconds"]))
        self.assertEqual(Decimal(actual["third_cycle_elapsed_seconds"])-
                         Decimal(actual["third_prestige_ready_since_second_seconds"]),
                         Decimal("0.1"))
        self.assertEqual(actual["third_after_UI"]["times"],3)
        self.assertEqual(actual["third_after_UI"]["lifetimeShards"],"3")
        self.assertEqual(actual["third_after_UI"]["p1"],"1")
        self.assertFalse(actual["new_M3_certification"])
        self.assertEqual(len(actual["source_original_file_sha256"]),64)

    def test_actual_two_original_native_third_prestige_cycles_and_shards(self):
        records=json.loads((ROOT/"growth-models/shark-third-native-two-policy-results-20261214.json").read_text())
        self.assertEqual(records["source_commit"],MOD.PIN)
        self.assertEqual(records["source_files_sha256_checked"],56)
        self.assertEqual(records["source_original_workflow_run_id"],49233745050)
        policies={entry["policy"]:entry for entry in records["policies"]}
        self.assertEqual(set(policies),{"buy-p1","save-shard"})
        for name,row in policies.items():
            with self.subTest(policy=name):
                self.assertEqual(Decimal(row["third_UI_reset_seconds"])-
                                 Decimal(row["second_UI_reset_seconds"]),
                                 Decimal(row["third_UI_reset_since_second_seconds"]))
                self.assertEqual(Decimal(row["third_UI_reset_since_second_seconds"])-
                                 Decimal(row["third_UI_ready_since_second_seconds"]),Decimal("0.1"))
                self.assertEqual(row["third_post_UI"]["prestige_times"],3)
                self.assertEqual(row["third_post_UI"]["lifetime_shards"],"3")
                self.assertEqual(len(row["original_source_result_sha256"]),64)
        self.assertEqual(Decimal(records["buy_p1_cycle_advantage_game_seconds"]),
                         Decimal(policies["save-shard"]["third_UI_reset_since_second_seconds"])-
                         Decimal(policies["buy-p1"]["third_UI_reset_since_second_seconds"]))
        self.assertEqual(Decimal(records["buy_p1_cycle_advantage_percent_of_saving"]),
                         Decimal("67.03093687374749498997995991983967935872"))
        self.assertEqual(Decimal(records["buy_p1_policy_third_UI_total_game_seconds_advantage"]),
                         Decimal("8562.8"))
        self.assertEqual(policies["buy-p1"]["third_post_UI"]["p1"],"1")
        self.assertEqual(policies["save-shard"]["third_post_UI"]["p1"],"0")
        self.assertFalse(records["automatic_balance_ready"])
        self.assertEqual(records["new_scoped_M3_certifications"],0)

    def test_synthetic_observed_paths_compute_cycle_delta(self):
        # Times below are synthetic TEST INPUTS ONLY, not native third-cycle data.
        stack,paths=self.cases(10598.7,19161.5)
        with stack:
            x=MOD.analyze(paths)
            self.assertEqual(x["policy_count"],2)
            self.assertEqual([p["third_cycle_seconds"] for p in x["policies"]],
                             [Decimal("2105.8"),Decimal("6387.2")])
            self.assertEqual(x["buy_p1_cycle_advantage_seconds"],Decimal("4281.4"))
            self.assertTrue(Decimal(60)<x["buy_p1_cycle_advantage_pct_of_save"]<Decimal(70))
            self.assertTrue(all(len(p["source_trace_sha256"])==64 for p in x["policies"]))
            self.assertFalse(x["new_independent_M3_certification"])
            self.assertFalse(x["automatic_balance_ready"])

    def test_missing_source_event_remains_right_censored(self):
        stack,paths=self.cases(None,19161.5)
        with stack:
            x=MOD.analyze(paths)
            self.assertIsNone(x["buy_p1_cycle_advantage_seconds"])
            self.assertTrue(x["policies"][0]["right_censored"])
            self.assertIsNone(x["policies"][0]["third_cycle_seconds"])

    def test_false_readiness_and_duplicate_policy_rejected(self):
        stack,paths=self.cases(10598.7,19161.5)
        with stack:
            bad=json.loads(paths[0].read_text())
            bad["policies"][0]["thirdReadySinceSecondReset"]=9
            paths[0].write_text(json.dumps(bad))
            with self.assertRaisesRegex(ValueError,"0.1s"):
                MOD.analyze(paths)
            paths[0].write_text(paths[1].read_text())
            with self.assertRaisesRegex(ValueError,"Duplicate"):
                MOD.analyze(paths)

    def test_altered_prior_source_cycle_rejected(self):
        stack,paths=self.cases(10598.7,19161.5)
        with stack:
            altered=json.loads(paths[0].read_text())
            altered["policies"][0]["secondReset"]=8492
            paths[0].write_text(json.dumps(altered))
            with self.assertRaisesRegex(ValueError,"first/second"):
                MOD.analyze(paths)


if __name__=="__main__":
    unittest.main()
