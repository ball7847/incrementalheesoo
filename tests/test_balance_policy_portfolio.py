"""Policy-portfolio event timing and post-reset production recovery regression."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import json
import subprocess
import sys
import unittest

from balance.policy_portfolio import policy_portfolio
from balance.model import load_config

ROOT = Path(__file__).resolve().parents[1]
ECONOMY = ROOT / "balance/examples/reset-recovery-economy.json"
VARIANTS = ROOT / "balance/examples/reset-recovery-policies.json"


class PolicyPortfolioTest(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ECONOMY)
        self.variants = load_config(VARIANTS)

    def test_reinvestment_resets_and_recovers_one_tick_after_reset(self):
        original = deepcopy(self.config)
        output = policy_portfolio(self.config, **self.variants)
        self.assertEqual(self.config, original)
        self.assertEqual(output["policy_count"], 3)
        self.assertEqual(output["baseline_policy"], "immediate-reinvest")
        fast, manual, idle = output["policies"]
        self.assertEqual(fast["goal_times"]["purchase:generator#1"], Decimal(1))
        self.assertEqual(fast["goal_times"]["prestige:ascend#1"], Decimal(3))
        self.assertEqual(fast["goal_times"]["prestige:ascend#2"], Decimal(6))
        self.assertEqual(fast["prestige_cycle_intervals_seconds"]["ascend"][0]["seconds"], Decimal(3))
        self.assertEqual(fast["rate_recovery"], {
            "status": "recovered", "reset_time": Decimal(3),
            "reference_time": Decimal(2), "reference_rate": Decimal(4),
            "recovery_time": Decimal(4), "seconds_after_reset": Decimal(1),
        })
        self.assertEqual(manual["goal_times"]["prestige:ascend#1"], Decimal(4))
        self.assertEqual(manual["goal_delta_vs_baseline_seconds"]["prestige:ascend#1"], Decimal(1))
        self.assertIsNone(idle["goal_times"]["prestige:ascend#1"])
        self.assertIsNone(idle["goal_delta_vs_baseline_seconds"]["prestige:ascend#1"])
        self.assertEqual(idle["rate_recovery"]["status"], "reset_not_observed")
        self.assertFalse(output["original_runtime_verified"])
        self.assertFalse(output["automatic_balance_ready"])

    def test_missing_recovery_when_no_production_is_restored(self):
        broken = deepcopy(self.config)
        broken["simulation"]["duration"] = 3
        portfolio = policy_portfolio(broken, self.variants["policies"][:2],
                                     {"prestige:ascend#1": "3"},
                                     self.variants["recovery"])
        self.assertEqual(portfolio["policies"][0]["rate_recovery"]["status"],
                         "not_recovered_within_horizon")
        self.assertIsNone(portfolio["policies"][0]["rate_recovery"]["seconds_after_reset"])

    def test_reject_unsafe_scope_and_duplicate_policy(self):
        policies = self.variants["policies"]
        with self.assertRaisesRegex(ValueError, "unique"):
            policy_portfolio(self.config, [policies[0], policies[0]], self.variants["goals"])
        with self.assertRaisesRegex(ValueError, "120000"):
            huge = deepcopy(self.config)
            huge["simulation"]["duration"] = "120000"
            policy_portfolio(huge, policies[:2], {"prestige:ascend#1": 3})
        with self.assertRaisesRegex(ValueError, "Unknown policy settings"):
            policy_portfolio(self.config, [{**policies[0], "typo": 4}, policies[1]],
                             self.variants["goals"])
        with self.assertRaisesRegex(ValueError, "Unknown"):
            policy_portfolio(self.config, policies[:2], {"prestige:missing#1": 3})
        with self.assertRaisesRegex(ValueError, "Recovery requires"):
            policy_portfolio(self.config, policies[:2], {"prestige:ascend#1": 3},
                             {"prestige": "ascend"})

    def test_cli_reports_numeric_events_and_null_without_hypothesizing(self):
        cmd = [sys.executable, "-m", "balance", "policy-portfolio", str(ECONOMY), str(VARIANTS)]
        run = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        payload = json.loads(run.stdout)
        self.assertEqual(Decimal(payload["policies"][0]["rate_recovery"]["seconds_after_reset"]), 1)
        self.assertIsNone(payload["policies"][2]["goal_times"]["prestige:ascend#1"])
        self.assertEqual(payload["goals_seconds"]["prestige:ascend#2"], "8")
        self.assertEqual(Decimal(payload["policies"][0]["final_rates"]["coins"]), Decimal(1))


if __name__ == "__main__":
    unittest.main()
