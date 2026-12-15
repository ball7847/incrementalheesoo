"""Explicit counterexample: original Shark clock != generic next_due scheduler.

The native Shark VM validates its clock fragment separately. This witness
shows why matching total game-time does not prove matching auto triggers.
"""
import json
from pathlib import Path

from .automation_lifecycle_runtime import run_automation_lifecycle
from .model import build_model
from .shark_source_clock_trace import replay_shark_automation_clock
from .structural_lifecycle import build_structure


def source_vs_generic_automation_clock_witness():
    common = {
        "automation_id": "shark",
        "initial_level": 0,
        "initial_enabled": True,
        "initial_unlocked": True,
    }
    single = replay_shark_automation_clock({
        **common, "steps": [{"dt": 2.6}],
    })
    segmented = replay_shark_automation_clock({
        **common, "steps": [
            {"dt": 0.5}, {"dt": 0.5}, {"dt": 0.5},
            {"dt": 0.5}, {"dt": 0.6},
        ],
    })
    economy = build_model({
        "currencies": {"ore": {"initial": "100", "rate": "0"}},
        "actions": {"miner": {"cost": {"ore": "1"}, "max_level": 10}},
    })
    structure = build_structure({
        "automations": {"auto": {
            "requires": [], "cost": {"ore": "1"},
            "operation": "purchase_action",
            "target": "miner", "interval": "1",
        }},
    }, currencies=["ore"], actions=["miner"])
    generic = run_automation_lifecycle(economy, structure, "2.6", "0.1")
    generic_events = [
        e for e in generic["events"] if e["type"] == "automatic_action"]
    single_count = single["trigger_call_count"]
    segmented_count = segmented["trigger_call_count"]
    generic_count = len(generic_events)
    if not (single_count == 1 and segmented_count == 2
            and generic_count == 2):
        raise ValueError("Source/generic clock counterexample no longer reproduces")
    if sum(x["dt_seconds_as_source_number"]
           for x in segmented["trace"]) != 2.6:
        # Only the display-of-schedule equality is checked to input
        # floating point tolerance below. The above value may round.
        raise ValueError("Source dt segmentation changed")
    return {
        "status": "verified_scope_clock_non_equivalence_counterexample",
        "source_commit": single["source_commit"],
        "clock_source": "js/calc.js",
        "same_cumulative_dt_source_number_seconds": 2.6,
        "one_source_calc_call": {
            "dt_calls": [2.6],
            "trigger_count": single_count,
            "leftover_clock_seconds": single["clock_state_after_last_call"],
        },
        "five_source_calc_calls": {
            "dt_calls": [0.5, 0.5, 0.5, 0.5, 0.6],
            "trigger_count": segmented_count,
            "leftover_clock_seconds": segmented["clock_state_after_last_call"],
        },
        "generic_hypothetical_purchase_action": {
            "step": "0.1", "duration": "2.6",
            "execution_count": generic_count,
            "first_event_times": [event["time"] for event in generic_events],
        },
        "same_clock_behavior_under_all_time_sampling": False,
        "source_clock_formula_native_VM_probe_available": True,
        "generic_automation_full_source_parity_verified": False,
        "source_full_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Only source clock trigger counts are compared. The source "
            "automatic action is not the same economic action as synthetic "
            "purchase_action, and the original game's actual normal-play "
            "calc(dt) call segmentation and offline time require measurement."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = source_vs_generic_automation_clock_witness()
    payload = json.dumps(report, default=str, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
