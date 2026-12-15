import unittest

from balance.structural_hybrid_benchmark import structural_hybrid_benchmark


class StructuralHybridBenchmarkTests(unittest.TestCase):
    def test_dynamic_economy_with_auto_and_reset(self):
        report = structural_hybrid_benchmark(baseline_ticks=6000, game_days=1)
        self.assertTrue(report["baseline_state_events_and_counters_identical"])
        self.assertGreater(report["baseline_automatic_action_count"], 0)
        self.assertEqual(report["baseline_reset_count"], 1)
        self.assertGreater(report["baseline_fixed_ticks_avoided"], 0)
        self.assertLess(report["baseline_hybrid_tick_evaluations"],
                        report["baseline_fixed_tick_evaluations"])
        self.assertEqual(report["long_horizon_game_seconds"], 86400)
        self.assertEqual(report["long_horizon_scheduled_resets"], 1)
        self.assertFalse(report["full_horizon_fixed_tick_speedup_measured"])
        self.assertFalse(report["real_human_28_days_modeled"])
        self.assertFalse(report["automatic_balance_ready"])

    def test_invalid_horizons_rejected(self):
        for args in (
            {"baseline_ticks": 1000},
            {"baseline_ticks": 30001},
            {"baseline_ticks": True},
            {"game_days": 0},
            {"game_days": 29},
            {"game_days": 1.5},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                structural_hybrid_benchmark(**args)


if __name__ == "__main__":
    unittest.main()
