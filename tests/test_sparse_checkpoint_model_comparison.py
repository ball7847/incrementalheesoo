import copy
import json
from pathlib import Path
import unittest
from decimal import Decimal
from balance.sparse_checkpoint_model_comparison import compare_sparse_model_windows

P=Path(__file__).resolve().parents[1]/"balance/examples/sparse-checkpoint-model-comparison.json"
def fixture():return json.loads(P.read_text(encoding="utf-8"))

class SparseCheckpointModelComparisonTests(unittest.TestCase):
    def test_same_game_clock_brackets_rebirth_and_layer(self):
        data=fixture()
        unchanged=copy.deepcopy(data)
        r=compare_sparse_model_windows(data)
        self.assertEqual(data,unchanged)
        self.assertEqual(r["within_observed_interval_count"],3)
        self.assertEqual(r["contradiction_count"],0)
        self.assertEqual({x["label"]:x["predicted_game_seconds"] for x in r["rows"]},
                         {"core_layer":Decimal(6),"rebirth_mark":Decimal(6),
                          "prestige":Decimal(12)})
        self.assertFalse(r["source_game_parity_verified"])

    def test_wrong_observed_window_reports_early_or_late(self):
        data=fixture()
        data["reference"]["checkpoints"][1]["flags"]["core_layer"]=True
        data["reference"]["checkpoints"][2]["flags"]["core_layer"]=True
        r=compare_sparse_model_windows(data)
        self.assertEqual(next(x for x in r["rows"] if x["label"]=="core_layer")["outcome"],"model_too_late")
        data=fixture()
        data["reference"]["checkpoints"][2]["flags"]["core_layer"]=False
        data["reference"]["checkpoints"][-1]["flags"]["core_layer"]=True
        data["reference"]["checkpoints"][1]["flags"]["core_layer"]=False
        r=compare_sparse_model_windows(data)
        self.assertEqual(next(x for x in r["rows"] if x["label"]=="core_layer")["outcome"],"model_too_early_or_censor_conflict")

    def test_censored_observation_not_promoted_to_match(self):
        data=fixture()
        for checkpoint in data["reference"]["checkpoints"]:
            checkpoint["flags"]["core_layer"]=False
        r=compare_sparse_model_windows(data)
        self.assertEqual(next(x for x in r["rows"] if x["label"]=="core_layer")["outcome"],
                         "model_too_early_or_censor_conflict")

    def test_wall_clock_or_missing_mapping_is_rejected(self):
        data=fixture()
        data["reference"]["time_axis"]="wall_elapsed_seconds"
        with self.assertRaises(ValueError):
            compare_sparse_model_windows(data)
        data=fixture()
        data["targets"]=data["targets"][:1]
        with self.assertRaises(ValueError):
            compare_sparse_model_windows(data)
        data=fixture()
        data["contract"]["evidence_scope"]="external_original_runtime"
        with self.assertRaises(ValueError):
            compare_sparse_model_windows(data)
