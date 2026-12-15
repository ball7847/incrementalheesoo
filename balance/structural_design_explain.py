"""Explain finite candidate timing windows and observed ablation differences.

No causal attribution from correlations or censored/missing executions.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def explain_design_portfolio(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio"}:
        raise ValueError("Expected exact portfolio input")
    report=evaluate_design_portfolio(spec["portfolio"])
    rows=[]
    for candidate in [report["baseline"],*report["candidate_results"]]:
        policies={}
        status_counts={"in_window":0,"too_early":0,"too_late":0,
                       "right_censored":0,"content_absent":0,"run_ineligible":0}
        for name,p in candidate["policies"].items():
            goals=[]
            for g in p["goal_observations"]:
                if p["status"]!="executed":
                    classification="run_ineligible"
                elif g["content_absent"]:
                    classification="content_absent"
                elif g["right_censored"] or g["observed"] is None:
                    classification="right_censored"
                elif g["qualified"]:
                    classification="in_window"
                elif g["observed"]<g["target"]-g["tolerance"]:
                    classification="too_early"
                else:
                    classification="too_late"
                status_counts[classification]+=1
                signed_error=(g["observed"]-g["target"]
                              if g["observed"] is not None else None)
                goals.append({
                    "event_type":g["type"],"id":g["id"],
                    "occurrence":g["occurrence"],"classification":classification,
                    "target":g["target"],"tolerance":g["tolerance"],
                    "observed":g["observed"],"signed_time_error":signed_error,
                    "absolute_time_error":g["absolute_error"],
                    "window_start":g["target"]-g["tolerance"],
                    "window_end":g["target"]+g["tolerance"],
                })
            policies[name]={
                "execution_status":p["status"],"goals":goals,
                "manual_attempts_observed":p["manual_attempts"],
                "automatic_actions_observed":p["automatic_actions"],
                "automatic_purchased_levels":p["automatic_purchased_levels"],
                "terminal_balance":p["terminal_balance"],
                "missing_scheduled_content":p["missing_scheduled_content"],
            }
        ablations=[]
        for item in candidate.get("ablations",[]):
            change={k:item[k] for k in ("group","id")}
            comparison=item.get("comparison")
            if item["status"]!="evaluated" or comparison is None:
                label="counterfactual_not_evaluable"
            elif any(x is None for x in comparison.values()):
                label="counterfactual_policy_ineligible"
            elif all(not any(time["delta"]!=0 for time in policy["goal_time_deltas"]
                                 if time["delta"] is not None)
                     and all(time["delta"] is not None for time in policy["goal_time_deltas"])
                     and policy["terminal_balance_delta"]==0
                     for policy in comparison.values()):
                label="no_observed_effect_within_scope"
            else:
                label="observed_counterfactual_difference"
            ablations.append({**change,"status":label,
                              "source_status":item["status"]})
        rows.append({
            "candidate_id":candidate["id"],"class":candidate["class"],
            "qualified":candidate["qualified"],
            "pareto_front":candidate.get("pareto_front"),
            "total_absolute_timing_error":candidate["total_absolute_timing_error"],
            "worst_policy_terminal_balance":candidate["worst_policy_terminal_balance"],
            "class_counts":status_counts,"policies":policies,"ablations":ablations,
        })
    return {
        "status":"synthetic_finite_design_explanation",
        "recommended_id":report["recommended_id"],
        "has_qualified_candidate":report["recommended_id"] is not None,
        "frontier_ids":report["frontier_ids"],"candidate_explanations":rows,
        "original_game_parity_verified":False,"automatic_balance_ready":False,
        "human_clicks_saved":None,
        "caveat":"Window classifications describe only observed synthetic "
                 "policy/event timing. Censored events are not delayed or "
                 "impossible by proof. Removing one content item is a "
                 "counterfactual under declared policies, not a universal "
                 "causal or dead-content finding.",
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    spec=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    content=json.dumps(explain_design_portfolio(spec),default=_json_safe,
                       ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(content,encoding="utf-8")
    else:print(content,end="")

if __name__=="__main__":
    main()
