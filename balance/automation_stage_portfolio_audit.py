"""Inspect first automation unlock/acquisition/activation/purchase per policy."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def audit_automation_stage_portfolio(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio"}:
        raise ValueError("Expected exactly one portfolio")
    report=evaluate_design_portfolio(spec["portfolio"])
    out=[]
    for candidate in [report["baseline"],*report["candidate_results"]]:
        per_policy=[]
        for policy_id,run in candidate["policies"].items():
            per_policy.append({
                "policy_id":policy_id, "status":run["status"],
                "stage_rows":list(run["automation_lifecycle_stages"].values())
                             if run["status"]=="executed" else None,
                "manual_attempts":run["manual_attempts"],
                "successful_automatic_action_events":run["automatic_actions"],
                "manual_input_savings_proven":False,
            })
        out.append({"candidate_id":candidate["id"],"policies":per_policy})
    return {
        "status":"observed_synthetic_automation_stages_by_policy",
        "candidate_results":out,
        "original_game_parity_verified":False,
        "manual_input_savings_proven":False,
        "automatic_balance_ready":False,
        "user_approved":False,
        "caveat":(
            "First observed game-second stages come from emitted synthetic "
            "events. No event is right-censored at the exact declared horizon, "
            "not certified as impossible. Acquisition may be paid or granted; "
            "activation can be lost on reset. An automatic purchase is not "
            "evidence that a manual click was actually replaced, or that "
            "the original game runs the same automation."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    value=json.dumps(audit_automation_stage_portfolio(raw),default=_json_safe,
                     ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(value,encoding="utf-8")
    else:print(value,end="")


if __name__=="__main__":
    main()
