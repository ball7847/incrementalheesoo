"""Original Shark time-versus-Shard Pareto regression tests."""
from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"growth-models/shark_third_policy_pareto.py"
SPEC=importlib.util.spec_from_file_location("shark_third_policy_pareto",SCRIPT)
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
SOURCE=ROOT/"growth-models/shark-third-native-two-policy-results-20261214.json"


class OriginalThirdPrestigeParetoTests(unittest.TestCase):
    def test_two_actual_source_policy_outcomes_are_nondominated(self):
        answer=MOD.evaluate()
        self.assertEqual(answer["nondominated_count"],2)
        self.assertEqual(answer["nondominated_policy_ids"],["buy-p1","save-shard"])
        self.assertEqual([x["time_game_seconds"] for x in answer["policies"]],
                         [Decimal("10598.7"),Decimal("19161.5")])
        self.assertEqual([x["liquid_shards"] for x in answer["policies"]],
                         [Decimal(2),Decimal(3)])
        self.assertEqual(answer["difference_buy_p1_vs_save"]["game_seconds_earlier_at_third_UI"],
                         Decimal("8562.8"))
        self.assertEqual(answer["difference_buy_p1_vs_save"]["third_cycle_seconds_saved"],
                         Decimal("4281.4"))
        self.assertTrue(answer["no_money_equivalent_assigned_to_shards"])
        self.assertFalse(answer["globally_optimal_policy_proven"])
        self.assertFalse(answer["automatic_balance_ready"])

    def test_dominance_filters_inferior_synthetic_choice(self):
        rows=[
            {"policy":"x","time_game_seconds":Decimal(100),"liquid_shards":Decimal(2)},
            {"policy":"y","time_game_seconds":Decimal(100),"liquid_shards":Decimal(3)},
            {"policy":"z","time_game_seconds":Decimal(150),"liquid_shards":Decimal(4)},
            {"policy":"bad","time_game_seconds":Decimal(200),"liquid_shards":Decimal(1)},
        ]
        self.assertEqual([x["policy"] for x in MOD.pareto(rows)],["y","z"])

    def test_duplicate_policy_and_invalid_numeric_source_rejected(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            MOD.pareto([{"policy":"x","time_game_seconds":Decimal(1),"liquid_shards":Decimal(0)}]*2)
        for bad in ["NaN","Infinity","-1",True]:
            with self.subTest(value=bad),self.assertRaises(ValueError):
                MOD.parse_decimal(bad)

    def test_tampered_source_rewards_and_cycle_rejected(self):
        record=json.loads(SOURCE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"tamper.json"
            for mode in ["time","rewards","policy","pin"]:
                item=json.loads(json.dumps(record))
                if mode=="time":item["policies"][0]["third_UI_reset_since_second_seconds"]="7"
                elif mode=="rewards":item["policies"][1]["third_post_UI"]["shards"]="9"
                elif mode=="policy":item["policies"][0]["policy"]="unsupported"
                else:item["source_commit"]="fake"
                path.write_text(json.dumps(item),encoding="utf-8")
                with self.subTest(mode=mode),self.assertRaises(ValueError):
                    MOD.evaluate(path)


if __name__=="__main__":
    unittest.main()
