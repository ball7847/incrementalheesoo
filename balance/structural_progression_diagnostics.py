"""Evidence-preserving progression bottleneck diagnostics for synthetic scenarios.

All times are game seconds, not user wall time; finite-horizon absence is
right-censoring, never evidence of an impossible or useless design.
"""
import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path

from .structural_scenario_cli import evaluate_structural_scenario, _json_safe

EVENT_KINDS = {"layer_unlock": "layers", "milestone": "milestones",
               "automation_unlock": "automations", "automation_activation": "automations",
               "automation_purchase": "automations", "automation_granted": "automations",
               "automation_speed_upgrade": "automations",
               "automatic_action": "automations",
               "automatic_reset": "resets", "scheduled_reset": "resets"}
AUTOMATION_EVENT_ORDER = ("automation_unlock", "automation_purchase",
                          "automation_granted", "automation_activation",
                          "automation_speed_upgrade", "automatic_action")


def diagnose_progression(spec):
    if (not isinstance(spec, dict) or set(spec) != {"scenario"} or
            not isinstance(spec["scenario"], dict)):
        raise ValueError("Diagnostic requires exactly one scenario object")
    scenario = spec["scenario"]
    structure = scenario.get("structure", {})
    if not isinstance(structure, dict):
        raise ValueError("Structure must be a mapping")
    report = evaluate_structural_scenario(scenario)
    events = report["event_timeline"]
    horizon = report["duration_game_seconds"]
    occurrence = {}
    counts = Counter()
    for row in events:
        kind, ident, time = row["type"], row["id"], row["time"]
        counts[kind] += 1
        occurrence.setdefault((kind, ident), []).append(time)
    layers = []
    milestones = []
    automations = []
    resets = []
    for group,output,observed_kind in (("layers",layers,"layer_unlock"),
                                       ("milestones",milestones,"milestone")):
        for ident in structure.get(group, {}):
            times = occurrence.get((observed_kind,ident), [])
            output.append({
                "id": ident, "first_time": times[0] if times else None,
                "right_censored": not bool(times),
                "status": "observed" if times else "unobserved_by_horizon",
            })
    for ident in structure.get("automations", {}):
        observed = {
            kind: occurrence.get((kind,ident), []) for kind in AUTOMATION_EVENT_ORDER
        }
        attempts = report["automation_trigger_attempts"].get(ident,0)
        executed = report["automatic_actions_executed"].get(ident,0)
        automations.append({
            "id": ident,
            "first_event_times": {kind: (times[0] if times else None)
                                  for kind,times in observed.items()},
            "trigger_attempts": attempts,
            "successful_action_triggers": executed,
            "success_rate": (Decimal(executed)/Decimal(attempts)
                             if attempts else None),
            "speed_upgrade_attempts": report.get("automation_speed_attempts",{}).get(ident,0),
            "speed_upgrades_bought": report.get("automation_speed_purchases",{}).get(ident,0),
            "levels_bought": report.get("automatic_purchased_levels",{}).get(ident,0),
            "non_execution_status": (
                "ran" if executed else
                "triggered_but_no_purchase" if attempts else
                "activated_but_no_due_trigger" if observed["automation_activation"] else
                "acquired_but_not_activated" if
                (observed["automation_purchase"] or observed["automation_granted"]) else
                "unlocked_not_acquired" if observed["automation_unlock"] else
                "unlock_unobserved_by_horizon"
            ),
            "dead_content_proven": False,
        })
    for ident in structure.get("resets",{}):
        times=sorted(occurrence.get(("automatic_reset",ident), [])+
                     occurrence.get(("scheduled_reset",ident), []))
        previous=Decimal(0)
        intervals=[]
        for moment in times:
            intervals.append(moment-previous)
            previous=moment
        resets.append({
            "id":ident, "observed_count":len(times),
            "event_times":times, "start_to_first_seconds":times[0] if times else None,
            "between_reset_seconds":intervals[1:],
            "intervals_from_origin":intervals,
            "last_observed_time":times[-1] if times else None,
            "next_occurrence_right_censored":True,
            "never_observed":not bool(times),
        })
    return {
        "status":"synthetic_progression_diagnostic",
        "duration_game_seconds":horizon, "evaluation_mode":report["evaluation_mode"],
        "event_count":len(events), "event_type_counts":dict(sorted(counts.items())),
        "layers":layers, "milestones":milestones,
        "automations":automations, "resets":resets,
        "checkpoint_snapshots":report["checkpoint_snapshots"],
        "right_censoring_at_game_seconds":horizon,
        "real_world_completion_time_observed":False,
        "source_game_parity_verified":False, "automatic_balance_ready":False,
        "caveat":"Absent events before finite horizon are right-censored, "
                 "not proven impossible/dead. Success rate counts observed "
                 "auto-buy trigger calls, not human effort or offline actions.",
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    spec=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    out=json.dumps(diagnose_progression(spec),default=_json_safe,ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(out,encoding="utf-8")
    else:print(out,end="")

if __name__=="__main__":
    main()
