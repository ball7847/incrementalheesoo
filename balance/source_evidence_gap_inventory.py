"""Source-anchored six-game evidence inventory; unknowns are explicit.

Each source catalog re-checks its frozen JSON Git-blob SHA and values.
No cross-game clock conversion, speculative progress score, or user edits.
"""
import argparse
import json
from pathlib import Path

from .source_checkpoint_catalog import evaluate_source_checkpoint_catalog
from .source_automation_clock_catalog import evaluate_source_automation_contracts
from .original_reset_boundary_workbench import evaluate_original_reset_boundaries

GAMES=("shark","tpt","dd","imr","ce","ad")


def audit_source_evidence_gaps(spec):
    if not isinstance(spec,dict) or spec:
        raise ValueError("Source evidence inventory accepts only empty request")
    checkpoints=evaluate_source_checkpoint_catalog({})
    automations=evaluate_source_automation_contracts({})
    resets=evaluate_original_reset_boundaries({})
    observations=checkpoints["observations"]
    rules=automations["automation_rules"]
    cases=resets["cases"]
    if ({x["game"] for x in observations}!=set(GAMES) or
        not {x["game"] for x in rules}<=set(GAMES) or
        not {x["game"] for x in cases}<=set(GAMES)):
        raise ValueError("Unexpected source game coverage")
    games=[]
    for game in GAMES:
        cp=[x for x in observations if x["game"]==game]
        auto=[x for x in rules if x["game"]==game]
        reset=[x for x in cases if x["game"]==game]
        timed=[x for x in cp if x["exact_event_timestamp_known"]]
        counts=[x for x in cp if not x["exact_event_timestamp_known"]]
        evidence_references = {
            "representative_checkpoints": [
                {"id": x["id"], "source_file": x["source_file"],
                 "source_blob_sha": x["source_blob_sha"],
                 "time_axis": x["time_axis"]} for x in cp],
            "automation_source_rules": [
                {"id": x["id"], "trigger_clock": x["trigger_clock"],
                 "evidence_scope": x["evidence_scope"],
                 "source_file": x["source_file"],
                 "source_blob_sha": x["source_blob_sha"]} for x in auto],
            "reset_boundary_cases": [
                {"id": x["id"], "source_file": x["source_path"],
                 "source_blob_sha": x["source_blob_sha"],
                 "normal_play_reachability_verified":
                    x["normal_play_reachability_verified"]} for x in reset],
        }
        native=[x for x in reset if x["id"]=="shark-first-native-dom-prestige"]
        injected=[x for x in reset if x["id"]!="shark-first-native-dom-prestige"]
        gaps=[
            "first_automation_unlock_acquisition_activation_execution_from_source_play",
            "normal_play_full_layer_reset_milestone_path",
            "full_game_original_parity_and_human_completion_time",
        ]
        if not auto:
            gaps.insert(0,"source_automation_rule_fixture_for_this_comparison")
        if not reset:
            gaps.insert(0,"source_reset_before_after_fixture_for_this_comparison")
        games.append({
            "game":game,
            "evidence_references":evidence_references,
            "verified_representative_checkpoint_count":len(cp),
            "source_game_second_checkpoint_count":len(timed),
            "count_not_timestamp_checkpoint_count":len(counts),
            "checkpoint_clock_axes":sorted({x["time_axis"] for x in cp}),
            "source_automation_declaration_count":len(auto),
            "source_native_automation_first_execution_times_observed":
                sum(x.get("first_execution_time") is not None for x in auto),
            "source_reset_before_after_cases":len(reset),
            "actual_chromium_dom_reset_cases":len(native),
            "injected_source_reset_cases":len(injected),
            "open_evidence_gaps":gaps,
            "original_full_game_parity_verified":False,
        })
    if (sum(row["verified_representative_checkpoint_count"] for row in games)!=
          checkpoints["observation_count"] or
        sum(row["source_automation_declaration_count"] for row in games)!=
          automations["observed_declaration_count"] or
        sum(row["source_reset_before_after_cases"] for row in games)!=
          resets["case_count"]):
        raise ValueError("Inconsistent independently verified source evidence counts")
    return {
        "status":"source_pinned_six_game_evidence_gap_inventory",
        "games":games,
        "source_game_count":len(games),
        "verified_checkpoint_observation_count":checkpoints["observation_count"],
        "automation_source_declaration_count":automations["observed_declaration_count"],
        "source_reset_before_after_case_count":resets["case_count"],
        "source_files_revalidated_on_each_request":True,
        "source_clock_conversion_performed":False,
        "any_native_first_automation_execution_time_verified":
            any(x["source_native_automation_first_execution_times_observed"] > 0
                for x in games),
        "original_full_game_parity_verified":False,
        "automatic_balance_ready":False,
        "user_game_changes_applied":False,
        "caveat":(
            "Three SHA-pinned source evidence catalogs, not full original "
            "games: original-source checkpoints may be fixture/policy times "
            "and must not be compared across clocks; automation rows are "
            "source declarations, not observed first activations. Shark has "
            "one native Chromium DOM first Prestige boundary; other reset "
            "cases are source-function injected state. Missing data is "
            "unknown, never zero mechanics or proof of absence."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    result=json.dumps(audit_source_evidence_gaps({}),ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(result,encoding="utf-8")
    else:print(result,end="")


if __name__=="__main__":
    main()
