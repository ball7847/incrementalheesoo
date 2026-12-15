"""Compare a synthetic runtime event to sparse bounds under one clock contract.

No fitting, interpolation, wall-to-game conversion or original-game certification.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .model import integer
from .sparse_checkpoint_windows import infer_sparse_event_windows
from .structural_scenario_cli import evaluate_structural_scenario, _json_safe

EVENTS = {"layer_unlock","milestone","automation_unlock",
          "automation_granted","automation_activation","automatic_action",
          "automatic_reset","scheduled_reset","any_reset"}


def compare_sparse_model_windows(spec):
    if (not isinstance(spec,dict) or set(spec)!={
        "scenario","reference","targets","contract"}):
        raise ValueError("Require scenario, reference, targets and clock contract")
    if spec["contract"]!={"time_axis":"game_seconds",
                          "evidence_scope":"synthetic_fixture_only"}:
        raise ValueError("Only the same declared synthetic game-second clock is supported")
    reference = infer_sparse_event_windows(spec["reference"])
    if reference["time_axis"]!="game_seconds":
        raise ValueError("Wall, calc tick, and source milliseconds cannot be converted")
    target_rows=spec["targets"]
    if not isinstance(target_rows,list) or not 1<=len(target_rows)<=100:
        raise ValueError("Expected one to 100 mapped event targets")
    expected={row["id"] for row in reference["event_windows"]}
    mapping={}
    for target in target_rows:
        if (not isinstance(target,dict) or set(target)!={"label","event_type","id","occurrence"}
                or target["label"] not in expected or
                target["label"] in mapping or
                target["event_type"] not in EVENTS or
                not isinstance(target["id"],str) or not target["id"]):
            raise ValueError("Invalid mapped event")
        occurrence=integer(target["occurrence"],1)
        mapping[target["label"]]=(target["event_type"],target["id"],occurrence)
    if set(mapping)!=expected:
        raise ValueError("Every reference event requires an explicit runtime mapping")
    report=evaluate_structural_scenario(spec["scenario"])
    events={}
    for event in report["event_timeline"]:
        k=(event["type"],event["id"])
        events.setdefault(k,[]).append(event["time"])
        if event["type"] in {"scheduled_reset","automatic_reset"}:
            events.setdefault(("any_reset",event["id"]),[]).append(event["time"])
    rows=[]
    for window in reference["event_windows"]:
        kind,ident,n=mapping[window["id"]]
        observations=events.get((kind,ident),[])
        prediction=observations[n-1] if len(observations)>=n else None
        lo,hi=window["last_confirmed_absent_time"],window["first_confirmed_present_time"]
        if window["observed_checkpoint_count"]==0:
            outcome="uninformative_no_reference_observations"
        elif prediction is None:
            outcome="model_event_unobserved_in_horizon" if hi is not None else "censor_compatible_unverified"
        elif lo is not None and prediction<=lo:
            outcome="model_too_early_or_censor_conflict"
        elif hi is not None and prediction>hi:
            outcome="model_too_late"
        elif hi is not None:
            outcome="within_observed_interval"
        else:
            outcome="censor_compatible_unverified"
        rows.append({
            "label":window["id"],"event_type":kind,"runtime_id":ident,
            "occurrence":n,"predicted_game_seconds":prediction,
            "lower_bound_open":lo,"upper_bound_closed":hi,
            "reference_right_censored":window["right_censored"],
            "outcome":outcome,"original_game_parity_verified":False,
        })
    return {
        "status":"synthetic_checkpoint_window_comparison",
        "comparison_contract":spec["contract"],
        "model_horizon_game_seconds":report["duration_game_seconds"],
        "rows":rows,
        "within_observed_interval_count":sum(
            row["outcome"]=="within_observed_interval" for row in rows),
        "contradiction_count":sum(
            row["outcome"] in ("model_too_early_or_censor_conflict",
                               "model_too_late","model_event_unobserved_in_horizon")
            for row in rows),
        "source_game_parity_verified":False,
        "real_human_time_inferred":False,
        "automatic_balance_ready":False,
        "caveat":(
            "Inputs are a synthetic same-clock fixture, not independent original "
            "game evidence. An event inside an observed interval is numerically "
            "consistent, not proof of accurate formula, player policy, or "
            "the precise moment of purchase. Right-censored observations are "
            "never counted as validated event timing."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    spec=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    out=json.dumps(compare_sparse_model_windows(spec),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(out,encoding="utf-8")
    else:print(out,end="")

if __name__=="__main__":main()
