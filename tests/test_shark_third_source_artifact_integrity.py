"""SHA-256 source byte verification tests for two original source policy files."""
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("shark_third_native_policy_analysis",
 ROOT/"growth-models/shark_third_native_policy_analysis.py")
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class SourceArtifactIntegrityTest(unittest.TestCase):
    def test_frozen_artifact_hashes_have_two_distinct_full_digests(self):
        summary=json.loads((ROOT/"growth-models/shark-third-native-two-policy-results-20261214.json").read_text())
        entries={row["policy"]:row for row in summary["policies"]}
        self.assertEqual(set(entries),{"buy-p1","save-shard"})
        self.assertEqual(len({row["original_source_result_sha256"] for row in entries.values()}),2)
        self.assertTrue(all(len(row["original_source_result_sha256"])==64 for row in entries.values()))

    def test_verified_source_hash_rejects_synthetic_json_and_tampering(self):
        # This fixture is an intentionally NON-original JSON and must never be
        # accepted as the real original Chromium run.
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            frozen=json.loads((ROOT/"games/shark/second-prestige-7200s-summary.json").read_text())
            (path/"games/shark").mkdir(parents=True)
            (path/"games/shark/second-prestige-7200s-summary.json").write_text(json.dumps(frozen))
            (path/"growth-models").mkdir()
            meta=json.loads((ROOT/"growth-models/shark-third-native-two-policy-results-20261214.json").read_text())
            paths=[]
            for policy in ("buy-p1","save-shard"):
                ref=next(x for x in frozen["policies"] if x["policy"]==policy)
                fake={
                  "game_id":"shark","version_id":MOD.PIN,"source_sha256_files_checked":56,
                  "original_first_second_reverified":True,
                  "third_prestige_horizon_after_second_seconds":7200,
                  "normal_human_play_verified":False,"automatic_balance_ready":False,
                  "model_level":"M2",
                  "policies":[{
                    "policy":policy,"firstReset":ref["firstReset"],
                    "secondReset":ref["secondReset"],"thirdReset":None,
                    "thirdReadySinceSecondReset":None,
                    "thirdPrestigeMissingReason":"not_observed_within_7200_post_second_reset_game_seconds",
                    "thirdUI":None,"actions":{"third":{}},"thirdCheckpoints":[],
                    "final":{"times":2}
                  }]
                }
                file=path/(policy+".json")
                file.write_text(json.dumps(fake),encoding="utf-8")
                paths.append(file)
            (path/"growth-models/shark-third-native-two-policy-results-20261214.json").write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                MOD.analyze(paths,root=path,verify_original_bytes=True)
            for item,file in zip(meta["policies"],paths):
                item["original_source_result_sha256"]=sha256(file.read_bytes()).hexdigest()
            (path/"growth-models/shark-third-native-two-policy-results-20261214.json").write_text(json.dumps(meta))
            result=MOD.analyze(paths,root=path,verify_original_bytes=True)
            self.assertTrue(result["source_original_json_bytes_verified"])
            self.assertTrue(all(row["right_censored"] for row in result["policies"]))
            paths[1].write_text(paths[1].read_text()+" ")
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                MOD.analyze(paths,root=path,verify_original_bytes=True)


if __name__=="__main__":
    unittest.main()
