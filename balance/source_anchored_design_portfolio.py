"""Read-only source-evidence pacing audit over a synthetic design portfolio.

A verified original-game checkpoint pair is an optional *relative pattern*
reference. Each candidate is evaluated by the same synthetic policies.
No original timestamp becomes a model goal or a real-world duration.
"""
import argparse
from fractions import Fraction
from decimal import Decimal
import json
from pathlib import Path

from .model import integer
from .source_native_progression_timelines import audit_native_progression_timelines
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def _selector(value):
    if (not isinstance(value, dict) or set(value) != {"type", "id", "occurrence"}
            or not isinstance(value["type"], str) or not value["type"]
            or not isinstance(value["id"], str) or not value["id"]):
        raise ValueError("Expected explicit synthetic goal selector")
    integer(value["occurrence"], 1)
    return value


def _rational(value):
    return {"numerator":value.numerator,"denominator":value.denominator}


def audit_source_anchored_design_portfolio(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "reference"}:
        raise ValueError("Expected a design portfolio and source pacing reference")
    reference=spec["reference"]
    if (not isinstance(reference,dict)
            or set(reference)!={"game","earlier_id","later_id","policy","earlier","later"}
            or not all(isinstance(reference[k],str) and reference[k]
                       for k in ("game","earlier_id","later_id","policy"))):
        raise ValueError("Invalid original-game reference and synthetic policy")
    earlier=_selector(reference["earlier"])
    later=_selector(reference["later"])
    if earlier==later or reference["earlier_id"]==reference["later_id"]:
        raise ValueError("Two distinct ordered events are required")
    # Inspect source-verified native event records. A shared root observation
    # cannot be attributed to an indexed policy, nor can count-only evidence.
    provenance=audit_native_progression_timelines({})
    matches=[]
    for trace in provenance["timelines"]:
        if trace["game"]!=reference["game"] or trace["policy_index"] is None:
            continue
        ids={record["id"]:record["observed_source_game_seconds"]
             for record in trace["events"]}
        if reference["earlier_id"] in ids and reference["later_id"] in ids:
            matches.append((trace,ids))
    if len(matches)!=1:
        raise ValueError("Source pair needs one SHA-pinned same-policy clock/origin")
    trace, timestamps=matches[0]
    source_a=timestamps[reference["earlier_id"]]
    source_b=timestamps[reference["later_id"]]
    if not 0 < source_a < source_b:
        raise ValueError("Source pair needs positive, strictly ordered timestamps")
    source_ratio=Fraction(source_b-source_a)/Fraction(source_a)
    report=evaluate_design_portfolio(spec["portfolio"])
    policy_id=reference["policy"]
    if not any(policy["id"]==policy_id for policy in report["policies"]):
        raise ValueError("Unknown synthetic policy for source-paced reference")
    for selector in (earlier,later):
        if not any(g["policy"]==policy_id and all(g[k]==selector[k]
                    for k in ("type","id","occurrence"))
                   for g in spec["portfolio"]["goals"]):
            raise ValueError("Pacing comparison requires explicit declared portfolio goals")
    rows=[]
    for cand in [report["baseline"],*report["candidate_results"]]:
        policy=cand["policies"][policy_id]
        by_goal={(r["type"],r["id"],r["occurrence"]):r
                 for r in policy["goal_observations"]}
        a=by_goal[(earlier["type"],earlier["id"],earlier["occurrence"])]["observed"]
        b=by_goal[(later["type"],later["id"],later["occurrence"])]["observed"]
        ratio,delta=None,None
        if policy["status"]!="executed":
            status="model_policy_ineligible"
        elif a is None or b is None:
            status="synthetic_events_right_censored"
        elif a<=0:
            status="synthetic_first_time_nonpositive"
        elif b<=a:
            status="synthetic_event_order_conflict"
        else:
            ratio=Fraction(b-a)/Fraction(a)
            delta=ratio-source_ratio
            status="reference_shape_comparable_not_parity"
        rows.append({
            "candidate_id":cand["id"],"synthetic_policy_status":policy["status"],
            "synthetic_timing_goals_qualified":cand["qualified"],
            "synthetic_first_game_seconds":a,"synthetic_second_game_seconds":b,
            "synthetic_relative_interval_to_first":_rational(ratio) if ratio is not None else None,
            "signed_ratio_difference":_rational(delta) if delta is not None else None,
            "absolute_ratio_difference":_rational(abs(delta)) if delta is not None else None,
            "outcome":status,
            "source_game_parity_certified":False,
        })
    observed=[r for r in rows if r["absolute_ratio_difference"] is not None]
    if observed:
        errors={row["candidate_id"]:abs(
            Fraction(row["signed_ratio_difference"]["numerator"],
                     row["signed_ratio_difference"]["denominator"])) for row in observed}
        nearest=min(observed,key=lambda r:(
            errors[r["candidate_id"]],r["candidate_id"]!="baseline",r["candidate_id"]))["candidate_id"]
    else:
        nearest=None
    return {
        "status":"source_reference_shape_observations",
        "source_game":reference["game"],
        "source_checkpoint_ids":[reference["earlier_id"],reference["later_id"]],
        "source_policy_index":trace["policy_index"],
        "source_clock_axis":trace["source_clock_axis"],
        "source_time_origin":trace["time_origin"],
        "source_file":trace["source_file"],"source_blob_sha":trace["source_blob_sha"],
        "source_relative_interval_to_first":_rational(source_ratio),
        "synthetic_policy":policy_id,
        "candidate_results":rows,
        "nearest_reference_shape_id_not_recommendation":nearest,
        "synthetic_goal_recommended_id":report["recommended_id"],
        "source_timestamps_used_as_synthetic_targets":False,
        "clock_conversion_performed":False,
        "original_game_parity_verified":False,
        "human_elapsed_time_predicted":False,
        "automatic_balance_ready":False,
        "user_approved":False,"applied":False,
        "caveat":(
            "The original SHA-verified fixture serves only as a relative "
            "time-shape reference for one explicitly indexed original policy. "
            "All candidates use their own declared synthetic policy/goals. "
            "Nearest shape is NOT a recommended gameplay design and exact "
            "ratio agreement is NOT original-game parity or player time."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    output=json.dumps(audit_source_anchored_design_portfolio(raw),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(output,encoding="utf-8")
    else:
        print(output,end="")


if __name__=="__main__":
    main()
