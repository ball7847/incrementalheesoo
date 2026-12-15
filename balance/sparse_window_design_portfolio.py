"""Finite synthetic design search constrained by sparse same-clock observations."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
from .sparse_checkpoint_windows import infer_sparse_event_windows
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def evaluate_sparse_design_portfolio(spec):
    required={"portfolio","reference","bindings","contract"}
    if not isinstance(spec,dict) or set(spec)!=required:
        raise ValueError("Expected portfolio, reference, bindings and contract")
    if spec["contract"]!={"time_axis":"game_seconds","evidence_scope":"synthetic_fixture_only"}:
        raise ValueError("Only a same-clock synthetic comparison is supported")
    windows=infer_sparse_event_windows(spec["reference"])
    if windows["time_axis"]!="game_seconds":
        raise ValueError("Cannot convert wall time, source ticks or ms")
    declared=spec["portfolio"]["goals"]
    binds=spec["bindings"]
    if not isinstance(binds,list) or len(binds)!=len(declared) or not 1<=len(binds)<=24:
        raise ValueError("Require a binding for every portfolio goal")
    indexed={}
    for b in binds:
        if not isinstance(b,dict) or set(b)!={"label","policy","type","id","occurrence"}:
            raise ValueError("Invalid mapping")
        if b["type"].endswith("_cycle") or b["label"] in indexed:
            raise ValueError("Cycle duration is not an absolute event time")
        indexed[b["label"]]=(b["policy"],b["type"],b["id"],b["occurrence"])
    expected={(g["policy"],g["type"],g["id"],g["occurrence"]) for g in declared}
    if (set(indexed)!={w["id"] for w in windows["event_windows"]}
            or set(indexed.values())!=expected or len(expected)!=len(binds)):
        raise ValueError("Mappings must cover goals and checkpoint targets exactly")
    report=evaluate_design_portfolio(spec["portfolio"])
    rows=[]
    for candidate in [report["baseline"],*report["candidate_results"]]:
        outcomes=[]
        for window in windows["event_windows"]:
            policy,typ,ident,occurrence=indexed[window["id"]]
            run=candidate["policies"][policy]
            goal=next(g for g in run["goal_observations"] if
                      (g["type"],g["id"],g["occurrence"])==(typ,ident,occurrence))
            t=goal["observed"]
            lower,upper=window["last_confirmed_absent_time"],window["first_confirmed_present_time"]
            if run["status"]!="executed":
                status="policy_ineligible"
            elif window["observed_checkpoint_count"]==0:
                status="reference_uninformative"
            elif t is None:
                status="model_missing_event" if upper is not None else "censor_compatible_unverified"
            elif lower is not None and t<=lower:
                status="model_too_early_or_censor_conflict"
            elif upper is not None and t>upper:
                status="model_too_late"
            elif upper is not None:
                status="within_observed_window"
            else:
                status="censor_compatible_unverified"
            outcomes.append({"label":window["id"],"predicted_game_seconds":t,
                             "window_lower_open":lower,"window_upper_closed":upper,
                             "status":status})
        passed=all(x["status"]=="within_observed_window" for x in outcomes)
        rows.append({
            "id":candidate["id"],"class":candidate["class"],
            "original_exact_goal_qualified":candidate["qualified"],
            "sparse_window_qualified":passed,
            "worst_policy_terminal_balance":candidate["worst_policy_terminal_balance"],
            "observations":outcomes,
        })
    qualified=sorted((row for row in rows if row["sparse_window_qualified"]),
                     key=lambda x:(-x["worst_policy_terminal_balance"],
                                   x["id"]!="baseline",x["id"]))
    return {
        "status":"synthetic_sparse_window_portfolio",
        "recommended_id":qualified[0]["id"] if qualified else None,
        "fully_observed_compatible_ids":[x["id"] for x in qualified],
        "candidate_results":rows,
        "clock_conversion_performed":False,
        "event_midpoints_invented":False,
        "original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "new_content_user_approved":False,
        "caveat":"Only synthetic same-clock checkpoint ranges. Missing and "
                 "right-censored events never qualify. Within-window predictions "
                 "do not establish precise purchase times, source-game parity "
                 "or real-world elapsed completion. Ranking uses declared "
                 "worst-policy terminal balance, not invented interval midpoints.",
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    out=json.dumps(evaluate_sparse_design_portfolio(raw),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(out,encoding="utf-8")
    else:print(out,end="")
if __name__=="__main__":main()
