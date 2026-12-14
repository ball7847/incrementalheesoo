"""Cross-policy design robustness: synthetic engine, not source game certification."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from balance.model import load_config
from balance.policy_portfolio import policy_portfolio
from balance.robust import policy_robust_grid

ROOT = Path(__file__).resolve().parents[1]
ECONOMY = ROOT / "balance/examples/reset-recovery-economy.json"
VARIANTS = ROOT / "balance/examples/reset-recovery-policies.json"


class RobustDesignTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ECONOMY)
        self.spec = load_config(VARIANTS)
        self.goals = {"purchase:generator#1": 3, "prestige:ascend#1": 5,
                      "prestige:ascend#2": 10}
        self.axes = {
            "/currencies/coins/rate": (1, 2, 2),
            "/prestiges/ascend/threshold": (7, 8, 2),
        }
        self.policies = self.spec["policies"][:2]

    def test_all_candidates_replayed_for_both_policies(self):
        before = deepcopy(self.config)
        report = policy_robust_grid(self.config, self.goals, self.axes, self.policies)
        self.assertEqual(self.config, before)
        self.assertEqual(report["candidate_count"], 4)
        self.assertEqual(report["policy_count"], 2)
        self.assertGreater(report["all_policy_feasible_candidate_count"], 0)
        self.assertTrue(report["best_sample"]["all_policies_meet_deadlines"])
        self.assertIsNotNone(report["best_sample"]["worst_case_normalized_timing_error"])
        for candidate in report["candidates"]:
            self.assertEqual(set(candidate["policy_goal_times"]), {"immediate-reinvest", "manual-every-2s"})
            self.assertEqual(set(candidate["policy_deadline_success"]), {"immediate-reinvest", "manual-every-2s"})
        self.assertFalse(report["source_runtime_verified"])
        self.assertFalse(report["automatic_balance_ready"])

    def test_missing_idle_policy_blocks_feasible_design(self):
        policies = [self.policies[0], self.spec["policies"][2]]
        report = policy_robust_grid(self.config, self.goals, self.axes, policies)
        self.assertEqual(report["all_policy_feasible_candidate_count"], 0)
        self.assertFalse(report["best_sample"]["all_policies_observed"])
        self.assertIsNone(report["best_sample"]["worst_case_normalized_timing_error"])
        self.assertIsNone(report["best_sample"]["policy_timing_error"]["idle"])

    def test_limits_prevent_large_simulation(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            policy_robust_grid(self.config, self.goals, self.axes, self.policies, max_candidates=3)
        with self.assertRaisesRegex(ValueError, "estimated ticks exceeds"):
            policy_robust_grid(self.config, self.goals, self.axes, self.policies, max_total_ticks=10)
        with self.assertRaisesRegex(ValueError, "2 to 4 policies"):
            policy_robust_grid(self.config, self.goals, self.axes, self.policies[:1])

    def test_cli_export_is_reproducible_across_policies(self):
        with tempfile.TemporaryDirectory() as temp:
            variants = Path(temp) / "policies.json"
            variants.write_text(json.dumps({"policies": self.policies, "goals": self.goals}), encoding="utf-8")
            exported = Path(temp) / "candidate.json"
            cmd = [sys.executable, "-m", "balance", "design-robust", str(ECONOMY), str(variants),
                   "--vary", "/currencies/coins/rate=1:2:2",
                   "--vary", "/prestiges/ascend/threshold=7:8:2",
                   "--best-config", str(exported)]
            run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            payload = json.loads(run.stdout)
            self.assertTrue(payload["best_sample"]["all_policies_meet_deadlines"])
            config = load_config(exported)
            audit = policy_portfolio(config, self.policies, self.goals)
            self.assertTrue(all(row["meets_all_deadlines"] for row in audit["policies"]))
            self.assertEqual(load_config(ECONOMY)["currencies"]["coins"]["rate"], "1")

    def test_cli_rejects_export_if_one_policy_never_resets(self):
        with tempfile.TemporaryDirectory() as temp:
            spec = Path(temp) / "spec.json"
            spec.write_text(json.dumps({"goals": self.goals,
                                        "policies": [self.policies[0], self.spec["policies"][2]]}),
                            encoding="utf-8")
            output = Path(temp) / "bad.json"
            run = subprocess.run([
                sys.executable, "-m", "balance", "design-robust", str(ECONOMY), str(spec),
                "--vary", "/currencies/coins/rate=1:2:2",
                "--vary", "/prestiges/ascend/threshold=7:8:2",
                "--best-config", str(output),
            ], cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("misses any policy deadline", run.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
