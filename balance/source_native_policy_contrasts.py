"""Curated same-event policy contrasts over SHA-verified source checkpoints.

Unlike within-policy progression intervals, these are explicitly declared
cross-policy comparisons of the SAME source fixture event semantics; no
different game, clock, time origin, or policy-specific unrelated goal is joined.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .source_checkpoint_catalog import evaluate_source_checkpoint_catalog

INDEX=Path(__file__).resolve().parents[1]/"growth-models/source-policy-goal-contrasts.json"


def compare_native_policy_goals(spec):
    if not isinstance(spec,dict) or spec:
        raise ValueError("Only an empty, provenance-verified native comparison request")
    declaration=json.loads(INDEX.read_text(encoding="utf-8"))
    if (not isinstance(declaration,dict) or set(declaration)!={"schema","scope","comparisons"}
            or declaration["schema"]!="curated_source_native_policy_goal_contrasts_v1"
            or not isinstance(declaration["comparisons"],list)
            or not 1<=len(declaration["comparisons"])<=12):
        raise ValueError("Invalid curated source policy comparison manifest")
    catalog=evaluate_source_checkpoint_catalog({})
    source={x["id"]:x for x in catalog["observations"]}
    raw=json.loads((INDEX.parent/"source-event-checkpoints.json").read_text(encoding="utf-8"))
    paths={row["id"]:row["path"] for row in raw["events"]}
    results=[]
    seen=set()
    for ref in declaration["comparisons"]:
        if (not isinstance(ref,dict) or set(ref)!={
                "id","game","event_semantics","policy_a_event_id",
                "policy_b_event_id","description"} or
                not all(isinstance(v,str) and v.strip() for v in ref.values())
                or ref["id"] in seen or ref["policy_a_event_id"]==ref["policy_b_event_id"]):
            raise ValueError("Invalid/duplicate source event policy contrast")
        seen.add(ref["id"])
        a=source.get(ref["policy_a_event_id"])
        b=source.get(ref["policy_b_event_id"])
        if a is None or b is None:
            raise ValueError("Comparison references unverified source event")
        first=paths[a["id"]]
        second=paths[b["id"]]
        if (not isinstance(first,list) or not isinstance(second,list)
                or len(first)<3 or len(second)<3
                or first[0]!="policies" or second[0]!="policies"
                or type(first[1]) is not int or type(second[1]) is not int
                or first[1]==second[1] or first[2:]!=second[2:]):
            raise ValueError("Same underlying source event field across distinct policies required")
        if (a["game"]!=ref["game"] or b["game"]!=ref["game"]
                or a["source_file"]!=b["source_file"]
                or a["source_blob_sha"]!=b["source_blob_sha"]
                or a["time_axis"]!=b["time_axis"]
                or a["time_origin"]!=b["time_origin"]
                or not a["exact_event_timestamp_known"]
                or not b["exact_event_timestamp_known"]):
            raise ValueError("Only same source fixture, clock, origin and timestamp units")
        x,y=Decimal(a["observed_value"]),Decimal(b["observed_value"])
        if x<0 or y<0:
            raise ValueError("Original event clock cannot be negative")
        results.append({
            "id":ref["id"],"game":ref["game"],
            "event_semantics":ref["event_semantics"],
            "description":ref["description"],
            "source_file":a["source_file"],"source_blob_sha":a["source_blob_sha"],
            "source_clock_axis":a["time_axis"],"time_origin":a["time_origin"],
            "source_field_suffix":first[2:],
            "policy_a_index":first[1],"policy_b_index":second[1],
            "policy_a_event_id":a["id"],"policy_b_event_id":b["id"],
            "policy_a_game_seconds":x,"policy_b_game_seconds":y,
            "b_minus_a_source_game_seconds":y-x,
            "earlier_policy":("a" if x<y else "b" if y<x else "same_source_tick"),
            "observed_difference_only":True,
            "optimal_policy_verified":False,
            "normal_human_playtime_verified":False,
        })
    return {
        "status":"source_pinned_curated_same_event_policy_contrasts",
        "source_catalog_observation_count":catalog["observation_count"],
        "compared_event_goal_count":len(results),
        "comparisons":results,
        "source_manifest_and_fixture_revalidated":True,
        "different_policy_same_semantic_event_explicitly_declared":True,
        "time_origin_or_game_clock_converted":False,
        "cross_game_policy_equivalence_claimed":False,
        "optimal_policy_verified":False,
        "original_full_game_parity_verified":False,
        "human_elapsed_playtime_predicted":False,
        "automatic_balance_ready":False,
        "user_game_changes_applied":False,
        "caveat":(
            "The two selected same-event policy contrasts are curated, not "
            "an exhaustive policy optimizer. Exact elapsed differences are "
            "between separate scripted source policy traces on one same "
            "game clock. No conversion to human wall time or source/synthetic "
            "gameplay parity; policy A/B may differ in other intermediate states "
            "or terminal balances that this table does not compare."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    from .structural_scenario_cli import _json_safe
    output=json.dumps(compare_native_policy_goals({}),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(output,encoding="utf-8")
    else:
        print(output,end="")


if __name__=="__main__":
    main()
