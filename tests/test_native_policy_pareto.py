"""Observed-only two-objective Pareto policies, with no fabricated goals."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("native_policy_pareto",ROOT/"growth-models/native_policy_pareto.py")
mod=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class NativeParetoPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual=mod.build()
        cls.expected=json.loads((ROOT/"growth-models/native-policy-pareto-frontier.json").read_text("utf-8"))
        cls.games={g["game_id"]:g for g in cls.actual["games"]}

    def test_source_derived_matches_frozen(self):
        self.assertEqual(self.actual,self.expected)

    def test_one_optimal_policy_in_rank_set(self):
        g=self.games["imr"]
        self.assertEqual(g["frontier_policy_ids"],["rank-muscler-5"])
        self.assertEqual(g["horizon_seconds"],100)
        self.assertEqual(g["money_unit"],"Mass")
        self.assertEqual(g["censored_policy_ids"],["idle"])
        self.assertEqual(g["achieved_count"],5)

    def test_early_unlock_versus_late_gold_frontier(self):
        g=self.games["dd"]
        self.assertEqual(g["frontier_policy_ids"],["miner-one","miner-reinvest"])
        self.assertEqual(g["money_unit"],"Gold")
        self.assertEqual(g["horizon_seconds"],600)
        self.assertEqual(g["achieved_count"],3)
        rejected=next(x for x in g["scored"] if x["policy_id"]=="miner-buy-max")
        self.assertEqual(rejected["dominated_by"],["miner-reinvest"])

    def test_unobserved_targets_not_assumed_infinite(self):
        self.assertEqual(self.actual["censored_policy_count"],3)
        self.assertEqual(self.games["dd"]["censored_policy_ids"],["idle","click-only"])
        for g in self.actual["games"]:
            self.assertIs(g["excluded_censored_from_pareto"],True)
            self.assertIs(g["complete_optimum_across_all_possible_policies"],False)

    def test_no_cross_game_currency_or_auto_balance_ranking(self):
        self.assertEqual(self.actual["source_policy_count"],16)
        self.assertIs(self.actual["cross_game_raw_money_comparison_allowed"],False)
        self.assertEqual(self.actual["strict_auto_balance_ready_count"],0)
        self.assertIs(self.actual["all_strategy_optimality_verified"],False)
        for g in self.actual["games"]: self.assertIs(g["automatic_balance_ready"],False)


if __name__=="__main__": unittest.main()
