"""Conservative event-time bounds from sparse checkpoints on ONE declared clock.

Never interpolates a purchase, unlock, milestone or reset to an exact timestamp.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .model import amount, integer
from .structural_scenario_cli import _json_safe

AXES = {
    "game_seconds", "wall_elapsed_seconds", "online_elapsed_seconds",
    "source_calc_ticks", "source_real_time_played_ms",
}


def infer_sparse_event_windows(spec):
    if (not isinstance(spec, dict) or
            set(spec) != {"time_axis", "checkpoints", "targets"}):
        raise ValueError("Expected explicit time axis, checkpoints and targets")
    axis, checkpoints, targets = (
        spec["time_axis"], spec["checkpoints"], spec["targets"])
    if axis not in AXES:
        raise ValueError("Unsupported or ambiguous time axis")
    if (not isinstance(checkpoints, list) or not 1 <= len(checkpoints) <= 512
            or not isinstance(targets, dict) or set(targets) != {"flags", "counts"}
            or not isinstance(targets["flags"], list)
            or not isinstance(targets["counts"], dict)):
        raise ValueError("Invalid bounded checkpoint or target specification")
    flags = targets["flags"]
    counts = targets["counts"]
    if (len(flags)+len(counts)>100 or len(set(flags))!=len(flags)
            or set(flags)&set(counts) or
            any(not isinstance(name,str) or not name or len(name)>100
                for name in [*flags,*counts])):
        raise ValueError("Duplicate or invalid target identifiers")
    minimums = {key: integer(value,1) for key,value in counts.items()}
    if not flags and not counts:
        raise ValueError("At least one tracked event is required")
    previous = None
    parsed = []
    for entry in checkpoints:
        if (not isinstance(entry, dict) or set(entry)!={"time","flags","counts"}
                or not isinstance(entry["flags"],dict)
                or not isinstance(entry["counts"],dict)
                or set(entry["flags"])-set(flags)
                or set(entry["counts"])-set(counts)):
            raise ValueError("Checkpoint must declare only known flags/counts")
        instant = amount(entry["time"])
        if previous is not None and instant<=previous:
            raise ValueError("Checkpoint times must be strictly increasing")
        if axis in ("source_calc_ticks","source_real_time_played_ms") and instant!=instant.to_integral_value():
            raise ValueError("Source ticks and millisecond stamps must be integers")
        if any(type(v) is not bool for v in entry["flags"].values()):
            raise ValueError("First-ever flag observations must be booleans")
        count_values = {key: integer(value,0) for key,value in entry["counts"].items()}
        parsed.append({"time":instant,"flags":entry["flags"],"counts":count_values})
        previous=instant

    output=[]
    for group, names in (("flags",flags),("counts",counts)):
        for name in names:
            last_absent, first_present, seen_positive, last_count = None,None,False,None
            known=0
            for row in parsed:
                if name not in row[group]:
                    continue
                value=row[group][name]
                if group=="counts":
                    if last_count is not None and value<last_count:
                        raise ValueError("Cumulative first-event counts cannot decrease")
                    last_count=value
                    present=value>=minimums[name]
                else:
                    present=value
                known+=1
                if seen_positive and not present:
                    raise ValueError("First-ever event evidence cannot revert")
                if present:
                    if not seen_positive:
                        first_present=row["time"]
                    seen_positive=True
                else:
                    last_absent=row["time"]
            right_censored = first_present is None
            output.append({
                "id":name,"type":"first_ever_flag" if group=="flags" else "count_threshold",
                "count_threshold":minimums[name] if group=="counts" else None,
                "last_confirmed_absent_time":last_absent,
                "first_confirmed_present_time":first_present,
                "lower_bound_open":last_absent is not None,
                "upper_bound_closed":first_present is not None,
                "interval_notation":(
                    f"({last_absent if last_absent is not None else '-infinity'}, "
                    f"{first_present}]" if first_present is not None else
                    f"({last_absent}, +infinity)" if last_absent is not None else
                    "unbounded_without_observations"),
                "observed_checkpoint_count":known,
                "right_censored":right_censored,
                "exact_event_time_observed":False,
            })
    return {
        "status":"sparse_checkpoint_event_windows",
        "time_axis":axis,
        "checkpoint_count":len(parsed),
        "first_checkpoint_time":parsed[0]["time"],
        "last_checkpoint_time":parsed[-1]["time"],
        "event_windows":output,
        "clock_conversion_performed":False,
        "source_game_parity_verified":False,
        "actual_purchase_timestamp_reconstructed":False,
        "caveat":(
            "Sparse first-ever flag / cumulative-count observations bound an "
            "event to (last observed absent, first observed present], not an "
            "exact event or purchase time. Unknown observations do not reset "
            "bounds. Values are never converted between game, online, wall "
            "and source clock units. Wall-time completion observations alone "
            "do not identify source-game economy or player policies."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    spec=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    out=json.dumps(infer_sparse_event_windows(spec),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(out,encoding="utf-8")
    else:print(out,end="")


if __name__=="__main__":
    main()
