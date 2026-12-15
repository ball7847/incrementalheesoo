import copy
import json
from pathlib import Path
import unittest
from decimal import Decimal
from balance.sparse_checkpoint_windows import infer_sparse_event_windows

P=Path(__file__).resolve().parents[1]/"balance/examples/sparse-checkpoint-windows.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class SparseCheckpointWindowsTests(unittest.TestCase):
    def test_28_day_wall_example_gives_only_intervals(self):
        spec=fixture()
        old=copy.deepcopy(spec)
        result=infer_sparse_event_windows(spec)
        self.assertEqual(spec,old)
        windows={x["id"]:x for x in result["event_windows"]}
        self.assertEqual(windows["layer_2"]["last_confirmed_absent_time"],Decimal(86400))
        self.assertEqual(windows["layer_2"]["first_confirmed_present_time"],Decimal(604800))
        self.assertEqual(windows["auto_miner"]["first_confirmed_present_time"],Decimal(259200))
        self.assertEqual(windows["rebirth"]["last_confirmed_absent_time"],Decimal(259200))
        self.assertEqual(windows["rebirth"]["first_confirmed_present_time"],Decimal(604800))
        self.assertEqual(windows["first_ending"]["first_confirmed_present_time"],Decimal(2419200))
        self.assertFalse(result["clock_conversion_performed"])
        self.assertFalse(result["actual_purchase_timestamp_reconstructed"])

    def test_right_censor_and_unknown_are_distinct(self):
        raw=fixture()
        raw["targets"]["flags"].append("unknown")
        result=infer_sparse_event_windows(raw)
        window=next(x for x in result["event_windows"] if x["id"]=="unknown")
        self.assertTrue(window["right_censored"])
        self.assertEqual(window["interval_notation"],"unbounded_without_observations")
        raw["checkpoints"][0]["flags"]["unknown"]=False
        result=infer_sparse_event_windows(raw)
        window=next(x for x in result["event_windows"] if x["id"]=="unknown")
        self.assertEqual(window["last_confirmed_absent_time"],Decimal(0))
        self.assertIsNone(window["first_confirmed_present_time"])

    def test_never_allow_first_ever_reversion_or_decreasing_count(self):
        raw=fixture()
        raw["checkpoints"][2]["flags"]["first_ending"]=True
        raw["checkpoints"][-1]["flags"]["first_ending"]=False
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
        raw=fixture()
        raw["checkpoints"][-1]["counts"]["rebirth"]=1
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)

    def test_different_clock_units_cannot_be_implicitly_converted(self):
        raw=fixture()
        raw["time_axis"]="source_calc_ticks"
        raw["checkpoints"][1]["time"]="12.5"
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
        raw["time_axis"]="source_real_time_played_ms"
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
        raw["time_axis"]="source_calc_ticks"
        raw["checkpoints"][1]["time"]="12"
        report=infer_sparse_event_windows(raw)
        self.assertEqual(report["time_axis"],"source_calc_ticks")
        self.assertFalse(report["clock_conversion_performed"])
        self.assertEqual(next(x for x in report["event_windows"] if x["id"]=="layer_2")["last_confirmed_absent_time"],Decimal(12))

    def test_unknown_name_or_duplicate_or_time_order_fails(self):
        raw=fixture()
        raw["checkpoints"][1]["time"]="0"
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
        raw=fixture()
        raw["checkpoints"][0]["flags"]["typo"]=True
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
        raw=fixture()
        raw["targets"]["flags"].append("layer_2")
        with self.assertRaises(ValueError):
            infer_sparse_event_windows(raw)
