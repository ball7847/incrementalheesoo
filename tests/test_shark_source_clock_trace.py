import unittest

from balance.shark_source_clock_trace import replay_shark_automation_clock


def spec(steps, *, unlocked=True, level=0, enabled=True, ident="shark"):
    return {
        "automation_id": ident, "initial_level": level,
        "initial_enabled": enabled, "initial_unlocked": unlocked,
        "steps": steps,
    }


class SharkSourceClockTraceTests(unittest.TestCase):
    def test_original_clock_sample_cadence(self):
        result = replay_shark_automation_clock(spec([
            {"dt": 0.5}, {"dt": 0.6},
            {"dt": 0.3}, {"dt": 0.7},
        ]))
        self.assertEqual([x["trigger_calls_cumulative"] for x in result["trace"]],
                         [0, 1, 1, 2])
        self.assertAlmostEqual(result["clock_state_after_last_call"], 0.1)
        self.assertFalse(result["full_original_calc_executed"])
        self.assertIsNone(result["real_player_automation_activation_time"])

    def test_large_dt_does_not_emit_multiple_triggers_in_one_calc(self):
        result = replay_shark_automation_clock(spec([
            {"dt": 2.6}, {"dt": 0.5},
        ]))
        self.assertEqual([x["trigger_calls_this_calc"] for x in result["trace"]],
                         [1, 1])
        self.assertEqual(result["trigger_call_count"], 2)
        self.assertAlmostEqual(result["trace"][0]["clock_remainder_seconds"], 0.6)

    def test_disable_or_lose_unlock_resets_accumulation(self):
        for middle in ({"dt": 0.25, "enabled": False},
                       {"dt": 0.25, "unlocked": False}):
            with self.subTest(middle=middle):
                again = ({"dt": 0.3, "enabled": True} if "enabled" in middle
                         else {"dt": 0.3, "unlocked": True})
                result = replay_shark_automation_clock(spec([
                    {"dt": 0.8}, middle, again, {"dt": 0.7},
                ]))
                self.assertEqual(
                    [row["trigger_calls_cumulative"] for row in result["trace"]],
                    [0, 0, 0, 1])
                self.assertEqual(result["trace"][1]["clock_remainder_seconds"], 0)

    def test_upgrade_level_and_omni_god_freeze(self):
        fast = replay_shark_automation_clock(spec([
            {"dt": 0.6, "level": 1}, {"dt": 0.4},
        ]))
        self.assertEqual(fast["trigger_call_count"], 1)
        self.assertAlmostEqual(fast["trace"][0]["interval_seconds"], 0.9)
        frozen = replay_shark_automation_clock(spec([
            {"dt": 0.7}, {"dt": 10, "omni_god": True},
            {"dt": 0.4},
        ]))
        self.assertEqual([x["trigger_calls_cumulative"] for x in frozen["trace"]],
                         [0, 0, 1])
        self.assertAlmostEqual(frozen["trace"][1]["clock_remainder_seconds"], 0.7)

    def test_original_registered_automation_separate_interval(self):
        outcome = replay_shark_automation_clock(spec([
            {"dt": 2}, {"dt": 7}, {"dt": 1},
        ], ident="core_reactor"))
        self.assertEqual([x["trigger_calls_this_calc"] for x in outcome["trace"]],
                         [0, 0, 1])
        self.assertEqual(outcome["source_commit"],
                         "7c4003568bc62e070cb35e612674efce9ee2ef90")

    def test_invalid_source_state_is_rejected(self):
        for steps in ([{"dt": -1}], [{"dt": True}],
                      [{"dt": float("inf")}], [{"dt": 1, "enabled": "yes"}],
                      [{"dt": 1, "unknown": 1}]):
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                replay_shark_automation_clock(spec(steps))
        with self.assertRaises(ValueError):
            replay_shark_automation_clock(spec([{"dt": 1}], ident="not_registered"))
        with self.assertRaises(ValueError):
            replay_shark_automation_clock(spec([{"dt": 1}], level=999))


if __name__ == "__main__":
    unittest.main()
