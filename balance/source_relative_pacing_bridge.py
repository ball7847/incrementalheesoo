"""Compare only dimensionless relative pacing between pinned native and synthetic.

Source and synthetic clocks are NEVER mapped into one another; exact rational
ratios are reported as reference-only shape comparisons, not source parity,
human playtime calibration, or a design recommendation.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from .model import integer
from .source_native_progression_timelines import audit_native_progression_timelines
from .structural_scenario_cli import evaluate_structural_scenario, _json_safe


def _fraction(value):
    if not value or value.denominator <= 0:
        raise ValueError("Invalid exact pacing fraction")
    return {"numerator": value.numerator, "denominator": value.denominator}


def _event_selector(value):
    if (not isinstance(value, dict)
            or set(value) != {"type", "id", "occurrence"}
            or not isinstance(value["type"], str) or not value["type"]
            or not isinstance(value["id"], str) or not value["id"]):
        raise ValueError("Synthetic event selector requires exact type/id/occurrence")
    integer(value["occurrence"], 1)
    return value


def compare_source_relative_pacing(spec):
    if not isinstance(spec, dict) or set(spec) != {"source", "synthetic"}:
        raise ValueError("Expected exact source and synthetic comparison")
    source, synthetic = spec["source"], spec["synthetic"]
    if (not isinstance(source, dict)
            or set(source) != {"game", "earlier_id", "later_id"}
            or not all(isinstance(x,str) and x for x in source.values())):
        raise ValueError("Source requires game and two checkpoint IDs")
    if (not isinstance(synthetic, dict)
            or set(synthetic) != {"scenario", "earlier", "later"}
            or not isinstance(synthetic["scenario"], dict)):
        raise ValueError("Synthetic scenario and two event selectors required")
    early_sel = _event_selector(synthetic["earlier"])
    late_sel = _event_selector(synthetic["later"])
    evidence = audit_native_progression_timelines({})
    traces = []
    for trace in evidence["timelines"]:
        if trace["game"] != source["game"] or trace["policy_index"] is None:
            continue
        records = {x["id"]:x for x in trace["events"]}
        if source["earlier_id"] in records and source["later_id"] in records:
            traces.append((trace,records))
    if len(traces) != 1:
        raise ValueError("Source checkpoint pair must belong to one explicit same-policy clock")
    trace, native = traces[0]
    first = native[source["earlier_id"]]["observed_source_game_seconds"]
    last = native[source["later_id"]]["observed_source_game_seconds"]
    if first <= 0 or last <= first:
        raise ValueError("Source timestamps must be strictly ordered and nonzero-based")
    source_ratio=Fraction(last-first) / Fraction(first)
    # A source time never becomes the declared model time target. This run
    # only uses the independently supplied synthetic model and its policy.
    model=evaluate_structural_scenario(synthetic["scenario"])
    timeline=model["event_timeline"]
    def moment(selector):
        times=[row["time"] for row in timeline
               if row["type"]==selector["type"] and row["id"]==selector["id"]]
        occurrence=selector["occurrence"]
        return times[occurrence-1] if len(times)>=occurrence else None
    a,b=moment(early_sel),moment(late_sel)
    ratio=None
    difference=None
    if a is None or b is None:
        status="synthetic_event_right_censored"
    elif a<=0:
        status="synthetic_first_timestamp_not_positive"
    elif b<=a:
        status="synthetic_event_order_conflict"
    else:
        ratio=Fraction(b-a)/Fraction(a)
        difference=ratio-source_ratio
        status="relative_pacing_observed_not_parity"
    return {
        "status":status,
        "source_game":source["game"],
        "source_checkpoint_ids":[source["earlier_id"],source["later_id"]],
        "source_file":trace["source_file"],
        "source_blob_sha":trace["source_blob_sha"],
        "source_policy_index":trace["policy_index"],
        "source_clock_axis":trace["source_clock_axis"],
        "source_time_origin":trace["time_origin"],
        "source_first_event_clock_seconds":first,
        "source_second_event_clock_seconds":last,
        "source_relative_interval_to_first":_fraction(source_ratio),
        "synthetic_first_event_clock_seconds":a,
        "synthetic_second_event_clock_seconds":b,
        "synthetic_relative_interval_to_first":_fraction(ratio) if ratio is not None else None,
        "synthetic_minus_source_relative_interval":(
            _fraction(difference) if difference is not None and difference>0 else
            {"numerator":difference.numerator,"denominator":difference.denominator}
            if difference is not None else None),
        "exact_dimensionless_ratio_equality":ratio==source_ratio if ratio is not None else None,
        "same_clock_assumed":False,
        "clock_conversion_performed":False,
        "source_event_timestamps_copied_as_model_goals":False,
        "original_game_parity_verified":False,
        "human_time_predicted":False,
        "automatic_balance_ready":False,
        "user_approved":False,
        "applied":False,
        "caveat":(
            "A scale-free mathematical timing-ratio comparison of two source "
            "fixture events (SHA-pinned, same policy and time origin) and "
            "two independently simulated synthetic events. Different game "
            "mechanics and clocks are NOT identified or equated. Equal ratios "
            "do not establish original-game equivalence, real-world time "
            "calibration, or user approval. Unobserved synthetic events do "
            "not receive invented timestamps."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"))
    out=json.dumps(compare_source_relative_pacing(raw),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(out,encoding="utf-8")
    else:
        print(out,end="")


if __name__=="__main__":
    main()
