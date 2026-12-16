"""Source-pinned timeline deltas may only use the same declared policy clock."""
from decimal import Decimal
import unittest

from balance.source_native_progression_timelines import audit_native_progression_timelines


class NativeSourceTimelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit_native_progression_timelines({})

    def test_all_six_games_checked_but_ad_count_never_converted(self):
        r=self.report
        self.assertEqual(r["source_game_count"],6)
        self.assertEqual(r["source_observation_count"],22)
        self.assertEqual(len(r["non_timestamp_observations"]),3)
        self.assertTrue(all(x["game"]=="ad" and x["reason"]=="count_not_timestamp"
                            for x in r["non_timestamp_observations"]))
        self.assertEqual(r["same_clock_adjacent_interval_count"],10)
        self.assertFalse(r["human_28day_shark_runtime_inferred"])
        self.assertFalse(r["cross_game_intervals_calculated"])
        self.assertFalse(r["clock_conversion_performed"])
        self.assertTrue(r["source_files_sha_revalidated"])

    def test_shark_source_script_first_shard_to_second_reset(self):
        groups=[x for x in self.report["timelines"] if x["game"]=="shark"]
        policy=next(g for g in groups if g["policy_index"]==1 and
                    g["time_origin"]=="fresh_start")
        self.assertEqual(policy["adjacent_intervals"][0]["from_id"],"shark-p1-purchased")
        self.assertEqual(policy["adjacent_intervals"][0]["to_id"],"shark-second-reset-p1")
        self.assertEqual(policy["adjacent_intervals"][0]["elapsed_source_game_seconds"],
                         Decimal("2105.7"))
        self.assertTrue(any(g["policy_index"] is None and g["event_count"]==1
                            for g in groups))
        self.assertTrue(any(g["time_origin"]=="since_first_reset" for g in groups))

    def test_native_dd_tpt_imr_ce_policy_intervals(self):
        pairs={(x["game"], d["from_id"], d["to_id"]):
               d["elapsed_source_game_seconds"]
               for x in self.report["timelines"] for d in x["adjacent_intervals"]}
        self.assertEqual(pairs[("dd","dd-first-dragon","dd-fire-unlocked")],
                         Decimal(436))
        self.assertEqual(pairs[("tpt","tpt-buy-at2-p11",
                                "tpt-delayed-p11-second-prestige")],Decimal("10.05"))
        self.assertEqual(pairs[("imr","imr-first-rank",
                                "imr-rank2-available")],Decimal("94.95"))
        self.assertEqual(pairs[("ce","ce-first-money-rotate",
                                "ce-first-digit-two")],Decimal("1.980"))

    def test_no_cross_scope_and_no_spurious_original_parity(self):
        for trace in self.report["timelines"]:
            self.assertTrue(trace["source_file"].startswith("games/"+trace["game"]+"/"))
            self.assertEqual(len(trace["source_blob_sha"]),40)
            self.assertFalse(trace["normal_human_playtime_verified"])
            self.assertFalse(trace["full_game_parity_verified"])
            for interval in trace["adjacent_intervals"]:
                self.assertTrue(interval["same_declared_policy"])
                self.assertTrue(interval["same_source_clock"])
                self.assertGreaterEqual(interval["elapsed_source_game_seconds"],0)
        for invalid in ([],{"game":"shark"},{"source":"shark","claim_parity":True}):
            with self.assertRaises(ValueError):
                audit_native_progression_timelines(invalid)


if __name__=="__main__":
    unittest.main()
