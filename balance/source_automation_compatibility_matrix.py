"""Source-verified automation scheduler to generic-engine compatibility audit.

The catalog contains isolated source declarations, not executable end-to-end
normal play. Report representability of clock primitives separately from
complete operation/unlock/real time equivalence; do not synthesize game rules.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from .source_automation_clock_catalog import evaluate_source_automation_contracts
from .source_evidence_gap_inventory import GAMES


def audit_automation_rule_compatibility(spec):
    if not isinstance(spec,dict) or spec:
        raise ValueError("Compatibility audit accepts no speculative user mapping")
    catalog=evaluate_source_automation_contracts({})
    rules=catalog["automation_rules"]
    rows=[]
    for rule in rules:
        kind=rule["trigger_clock"]
        if kind=="source_automation_interval_seconds":
            primitive="activation_interval"
            classification="interval_clock_primitive_only"
            blocker="native unlock, payment, target and deployed execution not mapped"
            interval=rule["source_interval_seconds"]
            phase=None
            period=None
        elif kind=="source_tick_index":
            primitive="tick_phase"
            classification="tick_phase_without_verified_generic_step"
            blocker="period/phase are source ticks; generic model step duration not verified"
            interval=None
            phase=rule["phase_ticks"]
            period=rule["period_ticks"]
        elif kind=="nominal_callback_500ms_plus_wall_delta":
            primitive=None
            classification="unsupported_deployment_conflict_and_wall_delta"
            blocker="source deployment conflict and Date.now wall-delta not modeled as a generic clock"
            interval=None
            period=None
            phase=None
        else:
            raise ValueError("Unclassified source automation clock: "+kind)
        rows.append({
            "game":rule["game"],"source_id":rule["id"],
            "source_file":rule["source_file"],
            "source_blob_sha":rule["source_blob_sha"],
            "source_evidence_scope":rule["evidence_scope"],
            "source_clock":kind,
            "generic_trigger_clock_primitive":primitive,
            "clock_primitive_classification":classification,
            "source_interval_seconds":interval,
            "source_period_ticks":period,
            "source_phase_ticks":phase,
            "source_initially_unlocked":rule["initially_unlocked"],
            "source_unlock_predicate":rule["unlock_predicate"],
            "source_action":rule["action"],
            "complete_rule_representable_without_new_evidence":False,
            "native_first_unlock_game_seconds":rule["first_unlock_time"],
            "native_first_execution_game_seconds":rule["first_execution_time"],
            "original_deployed_behavior_verified":rule["deployed_runtime_parity_verified"],
            "missing_requirement":blocker,
        })
    if len(rows)!=catalog["observed_declaration_count"]:
        raise ValueError("Source automation counts changed unexpectedly")
    counts=Counter(row["clock_primitive_classification"] for row in rows)
    per_game=[]
    for name in GAMES:
        relevant=[row for row in rows if row["game"]==name]
        per_game.append({
            "game":name,
            "catalogued_rule_count":len(relevant),
            "primitive_classifications":dict(sorted(Counter(
                x["clock_primitive_classification"] for x in relevant).items())),
            "native_first_execution_times_observed":sum(
                x["native_first_execution_game_seconds"] is not None for x in relevant),
            "complete_generic_rule_mappings_verified":0,
            "uncatalogued_game_rules_are_unknown":True,
        })
    return {
        "status":"source_automation_primitive_gap_matrix",
        "source_catalog_game_count":catalog["source_game_count"],
        "compared_game_count":len(GAMES),
        "source_rule_count":len(rows),
        "rows":rows,
        "per_game":per_game,
        "primitive_classification_counts":dict(sorted(counts.items())),
        "complete_generic_rule_mappings_verified":0,
        "source_blobs_revalidated_per_request":True,
        "first_native_execution_times_known":False,
        "source_game_clock_conversion_performed":False,
        "original_full_game_parity_verified":False,
        "automatic_balance_ready":False,
        "user_game_changes_applied":False,
        "caveat":(
            "A matching activation_interval or tick_phase primitive is only "
            "syntactic capability; it does not prove native unlock, purchase, "
            "activation, operation, clock step size or deployed game behavior. "
            "DD wall-delta/deployment conflict remains unsupported. Missing "
            "source catalogs for AD/IMR/TPT are unknown, not evidence of no "
            "automation. No inferred human elapsed time or full-game parity."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    from .structural_scenario_cli import _json_safe
    out=json.dumps(audit_automation_rule_compatibility({}),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(out,encoding="utf-8")
    else:
        print(out,end="")


if __name__=="__main__":
    main()
