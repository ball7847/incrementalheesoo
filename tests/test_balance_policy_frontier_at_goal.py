"""User-economy goal-time vs spendable currency Pareto frontier regression."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.model import load_config
from balance.policy_frontier import policy_frontier
from balance.policy_portfolio import policy_portfolio

ROOT=Path(__file__).resolve().parents[1]
ECONOMY=ROOT/"balance/examples/goal-event-frontier-economy.json"
VARIANTS=ROOT/"balance/examples/goal-event-frontier-policies.json"


class PolicyGoalEventFrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=load_config(ECONOMY)
        cls.variants=load_config(VARIANTS)

    def test_event_phase_balances_and_nondominated_choices(self):
        result=policy_frontier(self.config,self.variants,"reach_five","shards")
        self.assertEqual(result["policy_count"],3)
        self.assertEqual(result["observed_count"],3)
        self.assertEqual(result["right_censored_count"],0)
        self.assertEqual(result["nondominated_policy_names"],["invest-at-zero","save-currency"])
        entries={row["name"]:row for row in result["observed_policies"]}
        self.assertEqual(entries["invest-at-zero"]["goal_time_game_seconds"],Decimal(2))
        self.assertEqual(entries["invest-at-zero"]["currency_balance_at_goal"],Decimal(0))
        self.assertEqual(entries["save-currency"]["goal_time_game_seconds"],Decimal(5))
        self.assertEqual(entries["save-currency"]["currency_balance_at_goal"],Decimal(1))
        self.assertEqual(entries["invest-at-three"]["goal_time_game_seconds"],Decimal(4))
        self.assertEqual(entries["invest-at-three"]["currency_balance_at_goal"],Decimal(0))
        self.assertEqual(result["dominated_by"]["invest-at-three"],["invest-at-zero"])
        self.assertFalse(result["global_policy_optimality_proven"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_portfolio_tracks_balances_at_exact_event_not_terminal(self):
        portfolio=policy_portfolio(self.config,self.variants["policies"],self.variants["goals"])
        by_name={row["name"]:row for row in portfolio["policies"]}
        fast=by_name["invest-at-zero"]
        self.assertEqual(fast["goal_event_balances"]["reach_five"]["coins"],Decimal(8))
        self.assertEqual(fast["goal_event_rates"]["reach_five"]["coins"],Decimal(4))
        # The common simulation horizon continues after the goal event.
        self.assertGreater(fast["final_balances"]["coins"],fast["goal_event_balances"]["reach_five"]["coins"])

    def test_missing_event_is_censored_not_a_fake_late_arrival(self):
        config=deepcopy(self.config)
        config["simulation"]["duration"]="3"
        definitions=deepcopy(self.variants)
        definitions["policies"][2]["activate_at"]="2"  # distinct late purchase still arrives by 3s
        definitions["goals"]["reach_five"]="3"
        result=policy_frontier(config,definitions,"reach_five","shards")
        self.assertEqual(result["right_censored_count"],1)
        self.assertEqual(result["right_censored_policies"][0]["name"],"save-currency")
        self.assertIsNone(result["right_censored_policies"][0]["goal_time_game_seconds"])
        self.assertEqual(result["nondominated_policy_names"],["invest-at-zero"])
        self.assertTrue(result["observed_policy_set_only"])

    def test_rejects_wrong_goal_currency_and_missing_policies(self):
        for goal,currency in [("absent","shards"),("reach_five","unregistered")]:
            with self.subTest(goal=goal,currency=currency),self.assertRaises(ValueError):
                policy_frontier(self.config,self.variants,goal,currency)
        with self.assertRaises(ValueError):
            policy_frontier(self.config,{"goals":self.variants["goals"]},"reach_five","shards")

    def test_cli_outputs_same_frontier(self):
        cmd=[sys.executable,"-m","balance","policy-frontier",str(ECONOMY),
             str(VARIANTS),"--goal","reach_five","--currency","shards"]
        result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=30)
        self.assertEqual(result.returncode,0,result.stderr)
        parsed=json.loads(result.stdout)
        self.assertEqual(parsed["nondominated_policy_names"],["invest-at-zero","save-currency"])
        self.assertFalse(parsed["original_runtime_verified"])


if __name__=="__main__":
    unittest.main()
