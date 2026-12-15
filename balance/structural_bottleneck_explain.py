"""Join static prerequisite risk and observed synthetic progression without causal overreach."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_dependency_audit import audit_structural_dependencies
from .structural_progression_diagnostics import diagnose_progression
from .structural_scenario_cli import _json_safe


def explain_structural_bottlenecks(spec):
    if not isinstance(spec,dict) or set(spec)!={"scenario"}:
        raise ValueError("Expected an exact scenario")
    static = audit_structural_dependencies(spec)
    observed = diagnose_progression(spec)
    blocked = set(static["potential_prerequisite_deadlock_nodes"])
    dependencies = {row["node"]:row for row in static["nodes"]}
    rows=[]
    kinds=(("layers","layers"),("milestones","milestones"),
           ("automations","automations"),("resets","resets"))
    for kind,collection in kinds:
        for entry in observed[collection]:
            node=f"{kind}/{entry['id']}"
            if kind in ("layers","milestones"):
                first=entry["first_time"]
                executed=first is not None
                diagnostic="event_observed" if executed else (
                    "cyclic_prerequisite_risk" if node in blocked else
                    "unobserved_within_declared_horizon")
            elif kind=="automations":
                first=entry["first_event_times"]["automatic_action"]
                executed=entry["successful_action_triggers"]>0
                diagnostic="action_executed" if executed else (
                    "cyclic_prerequisite_risk" if node in blocked else
                    entry["non_execution_status"])
            else:
                first=entry["start_to_first_seconds"]
                executed=entry["observed_count"]>0
                diagnostic="reset_observed" if executed else (
                    "cyclic_prerequisite_risk" if node in blocked else
                    "reset_not_observed_by_horizon")
            rows.append({
                "node":node,"kind":kind,"id":entry["id"],
                "first_observed_game_seconds":first,
                "observed":executed,
                "potential_static_cycle_dependency":node in blocked,
                "structural_dependencies":dependencies[node]["structural_dependencies"],
                "diagnosis":diagnostic,
                "economic_cause_proven":False,
                "source_game_cause_proven":False,
            })
    return {
        "status":"synthetic_static_dynamic_bottleneck_explanation",
        "duration_game_seconds":observed["duration_game_seconds"],
        "cycles":static["cycles"],
        "resource_source_warnings":[entry for entry in static["currencies"]
                                    if entry["no_declared_positive_source"]],
        "nodes":rows,
        "non_observed_nodes":sum(not entry["observed"] for entry in rows),
        "observed_nodes":sum(entry["observed"] for entry in rows),
        "original_game_parity_verified":False,
        "real_human_completion_time_observed":False,
        "automatic_balance_ready":False,
        "caveat":(
            "Joins source-independent synthetic event observations to a "
            "static prerequisite graph. A cycle is a potential hard gate "
            "under default empty unlock state; a missing event without "
            "cycles is merely unobserved within the horizon. Neither is "
            "proof that the original game's content is impossible or "
            "worthless, nor proof of an economic or player-policy cause."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    data=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    output=json.dumps(explain_structural_bottlenecks(data),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(output,encoding="utf-8")
    else:print(output,end="")

if __name__=="__main__":main()
