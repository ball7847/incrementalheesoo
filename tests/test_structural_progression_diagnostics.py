import copy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from balance.structural_progression_diagnostics import diagnose_progression

FIXTURE=Path(__file__).resolve().parents[1]/"balance/examples/structural-progression-diagnostic.json"

def fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))

class ProgressionDiagnosticsTests(unittest.TestCase):
    def test_reset_layer_milestone_and_nonexecution_censoring(self):
        spec=fixture()
        original=copy.deepcopy(spec)
        result=diagnose_progression(spec)
        self.assertEqual(spec,original)
        self.assertEqual(result["event_count"],sum(result["event_type_counts"].values()))
        bylayer={x["id"]:x for x in result["layers"]}
        self.assertEqual(bylayer["core_layer"]["first_time"],Decimal(6))
        self.assertTrue(bylayer["unreachable_layer"]["right_censored"])
        self.assertEqual(result["milestones"][0]["first_time"],Decimal(6))
        prestige=result["resets"][0]
        self.assertEqual(prestige["event_times"],[Decimal(6),Decimal(12)])
        self.assertEqual(prestige["between_reset_seconds"],[Decimal(6)])
        self.assertEqual(prestige["start_to_first_seconds"],Decimal(6))
        autos={x["id"]:x for x in result["automations"]}
        self.assertEqual(autos["auto"]["trigger_attempts"],6)
        self.assertEqual(autos["auto"]["successful_action_triggers"],2)
        self.assertEqual(autos["auto"]["success_rate"],Decimal(2)/Decimal(6))
        self.assertEqual(autos["unreachable"]["non_execution_status"],
                         "unlock_unobserved_by_horizon")
        self.assertFalse(autos["unreachable"]["dead_content_proven"])
        self.assertFalse(result["source_game_parity_verified"])

    def test_fixed_and_hybrid_same_diagnostics(self):
        base=fixture()
        fixed=diagnose_progression(base)
        base["scenario"]["accelerated"]=True
        hybrid=diagnose_progression(base)
        for key in ("layers","milestones","automations","resets","event_type_counts",
                    "checkpoint_snapshots"):
            self.assertEqual(fixed[key],hybrid[key])

    def test_locked_or_noreset_horizon_keeps_null(self):
        base=fixture()
        base["scenario"]["duration"]="5"
        base["scenario"]["checkpoint_times"]=["0"]
        short=diagnose_progression(base)
        self.assertIsNone(short["layers"][0]["first_time"])
        self.assertIsNone(short["resets"][0]["start_to_first_seconds"])
        self.assertEqual(short["resets"][0]["observed_count"],0)

    def test_input_schema_rejects_unfounded(self):
        for payload in ({},{"scenario":{},"pretend_source":True},[],{"scenario":[]}):
            with self.assertRaises(ValueError):
                diagnose_progression(payload)
