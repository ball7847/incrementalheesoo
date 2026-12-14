"""Regression against four original DodecaDragons Chromium 3600s source experiments."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("dd_seven_frontier",ROOT/"growth-models/dd_native_seven_policy_frontier.py")
mod=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class DDSevenPolicyFrontierTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources={key:json.loads(f.read_text(encoding="utf8")) for key,f in mod.FILES.items()}
        cls.frozen=json.loads(mod.OUT.read_text(encoding="utf8"))

    def test_frozen_source_rebuild(self):
        self.assertEqual(mod.build(self.sources),self.frozen)
        self.assertEqual(self.frozen["policy_count"],7)
        self.assertEqual([x["policy_id"] for x in self.frozen["policies"]],mod.IDS)
        self.assertFalse(self.frozen["new_original_runtime_executed"])
        self.assertFalse(self.frozen["automatic_balance_ready"])

    def test_wealth_and_production_frontier(self):
        rows={p["policy_id"]:p for p in self.frozen["policies"]}
        get=lambda name:rows[name]["frontiers"]["wealth_vs_rate"]
        nondom={x for x in rows if get(x)["status"]=="nondominated_observed"}
        self.assertEqual(nondom,{"miner-reinvest","cutoff1200","cutoff1800","cutoff2400"})
        self.assertEqual(get("miner-buy-max")["dominated_by"],["miner-reinvest"])
        self.assertEqual(get("cutoff600")["dominated_by"],["cutoff1200"])

    def test_adding_dragon_unlock_speed_preserves_first_unlock_strategy(self):
        rows={p["policy_id"]:p for p in self.frozen["policies"]}
        nondom={x for x,p in rows.items() if p["frontiers"]["dragon_wealth_rate"]["status"]=="nondominated_observed"}
        self.assertEqual(nondom,{"miner-one","miner-reinvest","cutoff1200","cutoff1800","cutoff2400"})
        self.assertEqual(rows["miner-one"]["objectives"]["first_dragon_seconds"],120)
        self.assertEqual(rows["miner-buy-max"]["objectives"]["first_dragon_seconds"],166)
        self.assertEqual(rows["cutoff1200"]["objectives"]["first_dragon_seconds"],165)

    def test_all_seven_have_same_source_and_scripted_gold_click_budget(self):
        self.assertEqual(self.frozen["source_git_files_sha256_checked"],22)
        self.assertEqual(self.frozen["recorded_source_deployment_conflicts"],2)
        for p in self.frozen["policies"]:
            self.assertEqual(p["clicks"],3600)
            self.assertEqual(p["dragon_unlock_purchases"],1)
            self.assertEqual(self.frozen["horizon_game_seconds"],3600)
            self.assertGreaterEqual(float(p["objectives"]["gold_balance_at_3600"]),0)

    def test_malformed_source_or_unverified_flag_rejected(self):
        src=json.loads(json.dumps(self.sources))
        src["sweep"]["automatic_balance_ready"]=True
        with self.assertRaises(ValueError):
            mod.build(src)
        src=json.loads(json.dumps(self.sources))
        src["reinvest"]["source_commit"]="incorrect"
        with self.assertRaises(ValueError):
            mod.build(src)
        src=json.loads(json.dumps(self.sources))
        src["stop1200"]["final"]["gold"]="NaN"
        with self.assertRaises(ValueError):
            mod.build(src)


if __name__=="__main__":
    unittest.main()
