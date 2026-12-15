"""Conservative actual-purchase audit for new synthetic economic ACTIONS.

New currencies and edited economic content are NOT yet certified as useful.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio, _apply
from .structural_scenario_cli import _json_safe


def audit_added_action_usage(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio"}:
        raise ValueError("Expected exactly one declared portfolio")
    report=evaluate_design_portfolio(spec["portfolio"])
    baseline=spec["portfolio"]["scenario"]
    results=[]
    for candidate in report["candidate_results"]:
        added=[change["id"] for change in candidate["changes"]
               if change["group"]=="actions" and
               change["id"] not in baseline["economy"].get("actions",{})]
        variant=_apply(baseline,candidate["changes"])
        automations=variant["structure"].get("automations",{})
        tracked=[]
        for action in added:
            observations=[]
            for policy_id,p in candidate["policies"].items():
                manual=p["manual_purchases_by_action"]
                auto=p["automatic_purchased_levels_by_automation"]
                if manual is None or auto is None:
                    observations.append({
                        "policy_id":policy_id,"status":"not_evaluated",
                        "manual_purchases":None,"auto_purchased_levels":None})
                    continue
                auto_levels=sum(
                    auto.get(aid,0) for aid,definition in automations.items()
                    if definition.get("target")==action)
                manual_count=manual.get(action,0)
                observations.append({
                    "policy_id":policy_id,
                    "status":"purchased" if manual_count+auto_levels>0 else
                             "no_purchase_observed_by_horizon",
                    "manual_purchases":manual_count,
                    "auto_purchased_levels":auto_levels})
            tracked.append({
                "action_id":action,
                "purchased_in_any_policy":any(x["status"]=="purchased" for x in observations),
                "policies":observations})
        covered=all(x["purchased_in_any_policy"] for x in tracked)
        results.append({
            "candidate_id":candidate["id"],
            "original_goal_qualified":candidate["qualified"],
            "new_action_purchase_coverage":covered,
            "goal_and_action_coverage_qualified":candidate["qualified"] and covered,
            "added_actions":tracked,
            "new_currency_usage_audited":False,
            "existing_actions_utility_audited":False})
    return {
        "status":"synthetic_new_economic_action_purchase_audit",
        "candidate_results":results,
        "actions_coverage_qualified_ids":[x["candidate_id"] for x in results
                                          if x["goal_and_action_coverage_qualified"]],
        "original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "caveat":(
            "New actions are counted as used only if bought manually or "
            "through an observed automatic purchase; reset action levels "
            "can return to zero afterwards. No claim of economic efficiency "
            "or production contribution, nor proof an unpurchased action "
            "would never be useful. New currency usage and edits to existing "
            "content are out of scope. This does not alter the existing "
            "structural-only content coverage gate."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    src=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    result=json.dumps(audit_added_action_usage(src),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(result,encoding="utf-8")
    else:print(result,end="")

if __name__=="__main__":main()
