"""Report executed synthetic reset preservation and recovery by policy.

All transitions originate from verified same-tick before/after runtime states.
Unavailable policies and missing event counts remain explicit, not zero.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def audit_reset_design(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio"}:
        raise ValueError("Expected one synthetic portfolio")
    report=evaluate_design_portfolio(spec["portfolio"])
    results=[]
    for candidate in report["candidate_results"]:
        policies=[]
        for policy_id,run in candidate["policies"].items():
            if run["status"]!="executed":
                policies.append({
                    "policy_id":policy_id,"status":run["status"],
                    "transition_count":None,"scheduled_count":None,
                    "automatic_count":None,"preserved_count":None,
                    "cleared_count":None,"reward_by_currency":None,"transitions":None,
                    "action_level_recovery":None,
                    "production_rate_recovery":None,
                    "credited_rate_recovery":None})
                continue
            records=run["reset_transition_audits"]
            rewards={}
            for row in records:
                currency=row["reward_currency"]
                rewards[currency]=rewards.get(currency,Decimal(0))+row["reward_observed"]
            policies.append({
                "policy_id":policy_id,"status":"executed",
                "transition_count":len(records),
                "scheduled_count":sum(r["kind"]=="scheduled_reset" for r in records),
                "automatic_count":sum(r["kind"]=="automatic_reset" for r in records),
                "preserved_count":sum(t["preserved"] for r in records for t in r["targets"]),
                "cleared_count":sum(t["changed"] and not t["preserved"]
                                    for r in records for t in r["targets"]),
                "reward_by_currency":rewards,"transitions":records,
                "action_level_recovery":run["post_reset_action_recovery"],
                "production_rate_recovery":run["post_reset_production_rate_recovery"],
                "credited_rate_recovery":run["post_reset_credited_rate_recovery"],
                "all_currency_balances_reconciled":run["currency_conservation"]["all_balanced"],
            })
        results.append({
            "candidate_id":candidate["id"],"goal_qualified":candidate["qualified"],
            "policies":policies,
        })
    return {
        "status":"executed_synthetic_reset_transition_report",
        "candidate_results":results,
        "original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "user_approved":False,
        "caveat":(
            "Same-tick synthetic reset before/after audit only; existing "
            "scheduled and automatic declared resets. A missing, ineligible or "
            "budget-exhausted policy has null, not zero, observations. "
            "Conditional keep is evaluated on PRE-reset state. Exact ledger "
            "reconciliation is required. This does not show that a reset "
            "was reached or timed by a person in an original game."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    src=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    value=json.dumps(audit_reset_design(src),default=_json_safe,ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(value,encoding="utf-8")
    else:print(value,end="")


if __name__=="__main__":
    main()
