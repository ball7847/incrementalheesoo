import unittest
from decimal import Decimal
from balance.clock_policy import account_clock_sessions


class ClockAccountingTests(unittest.TestCase):
    def test_distinguish_wall_online_offline_and_closed(self):
        r = account_clock_sessions([
            {"mode": "online", "duration_seconds": "3600", "manual_seconds": "300"},
            {"mode": "offline", "duration_seconds": "7200",
             "production_multiplier": "0.5", "credit_cap_seconds": "3600"},
            {"mode": "closed", "duration_seconds": "10800"},
        ])
        self.assertEqual(r["wall_elapsed_seconds"], Decimal(21600))
        self.assertEqual(r["online_game_clock_seconds"], Decimal(3600))
        self.assertEqual(r["offline_wall_seconds"], Decimal(7200))
        self.assertEqual(r["offline_production_equivalent_seconds"], Decimal(1800))
        self.assertEqual(r["total_production_equivalent_seconds"], Decimal(5400))
        self.assertEqual(r["manual_interaction_seconds"], Decimal(300))
        self.assertFalse(r["actual_completion_time_observed"])

    def test_missing_manual_minutes_must_remain_unknown(self):
        r = account_clock_sessions([
            {"mode": "online", "duration_seconds": "3600"},
            {"mode": "offline", "duration_seconds": "200", "production_multiplier": 0},
        ])
        self.assertIsNone(r["manual_interaction_seconds"])

    def test_28_day_wall_record_is_not_28_day_game_clock(self):
        r = account_clock_sessions([
            {"mode": "online", "duration_seconds": 3600},
            {"mode": "closed", "duration_seconds": 2415600},
        ])
        self.assertEqual(r["wall_elapsed_seconds"], Decimal(2419200))
        self.assertEqual(r["total_production_equivalent_seconds"], Decimal(3600))

    def test_refuse_to_guess_offline_rules_or_manual_time(self):
        cases = [
            [{"mode": "offline", "duration_seconds": 10}],
            [{"mode": "online", "duration_seconds": 10, "manual_seconds": 11}],
            [{"mode": "offline", "duration_seconds": 10, "production_multiplier": 2}],
            [{"mode": "closed", "duration_seconds": 0}],
            [{"mode": "online", "duration_seconds": 1, "production_multiplier": "1"}],
        ]
        for sessions in cases:
            with self.subTest(sessions=sessions), self.assertRaises(ValueError):
                account_clock_sessions(sessions)


if __name__ == "__main__":
    unittest.main()
