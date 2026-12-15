import unittest
from balance.event_jump_benchmark import benchmark_fixed_vs_event_jump


class SyntheticEventBenchmarkTests(unittest.TestCase):
    def test_short_parity_and_long_time_are_separately_reported(self):
        report = benchmark_fixed_vs_event_jump(baseline_ticks=400, game_days=28)
        self.assertTrue(report["baseline_event_trace_identical"])
        self.assertEqual(report["theoretical_fixed_ticks_for_long_horizon"], "48384000")
        self.assertEqual(report["long_horizon_final_balances"], {"ore": "1000"})
        self.assertEqual(report["long_horizon_final_milestones"],
                         {"m1": "200.00", "m2": "2000.00"})
        self.assertFalse(report["full_tick_original_game_speedup_measured"])
        self.assertFalse(report["real_player_days_modeled"])
        self.assertGreaterEqual(report["long_horizon_event_jump_wall_seconds"], 0)

    def test_invalid_work_limits(self):
        for args in ({"baseline_ticks": 0}, {"baseline_ticks": 100001},
                     {"game_days": 0}, {"game_days": 366}, {"step": "0"}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                benchmark_fixed_vs_event_jump(**args)


if __name__ == "__main__":
    unittest.main()
