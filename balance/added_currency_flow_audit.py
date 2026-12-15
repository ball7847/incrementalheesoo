"""Check observed gross inflow AND purchase consumption of new synthetic currencies.

Currency stock, source declarations, and resets alone are not evidence of
actual economic circulation. No marginal utility or real-game parity claimed.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

SPENDING = ("spent_manual", "spent_automatic", "spent_layer",
            "spent_automation", "spent_speed")


def audit_added_currency_flows(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Expected exactly one structural portfolio")
    report = evaluate_design_portfolio(spec["portfolio"])
    existing = spec["portfolio"]["scenario"]["economy"]["currencies"]
    candidates = []
    eligible = []
    for candidate in report["candidate_results"]:
        added = [c["id"] for c in candidate["changes"]
                 if c["group"] == "currencies" and c["id"] not in existing]
        currencies = []
        for ident in added:
            policies = []
            for policy_id, row in candidate["policies"].items():
                ledger = row["currency_ledger"]
                if ledger is None:
                    policies.append({
                        "policy_id": policy_id, "status": "not_evaluated",
                        "produced": None, "reset_reward": None,
                        "purchase_spend": None, "reset_wiped": None,
                    })
                    continue
                flow = ledger[ident]
                spent = sum((flow[key] for key in SPENDING), Decimal(0))
                supplied = flow["produced"] + flow["reset_reward"]
                status = ("produced_and_spent" if supplied > 0 and spent > 0
                          else "produced_not_spent" if supplied > 0
                          else "spent_without_new_inflow" if spent > 0
                          else "no_flow_observed_by_horizon")
                policies.append({
                    "policy_id": policy_id, "status": status,
                    "produced": flow["produced"],
                    "reset_reward": flow["reset_reward"],
                    "purchase_spend": spent,
                    "reset_wiped": flow["reset_wiped"],
                })
            currencies.append({
                "currency_id": ident,
                "produced_and_spent_in_same_policy": any(
                    p["status"] == "produced_and_spent" for p in policies),
                "policies": policies,
            })
        qualifies = all(row["produced_and_spent_in_same_policy"] for row in currencies)
        if qualifies and candidate["qualified"]:
            eligible.append(candidate["id"])
        candidates.append({
            "candidate_id": candidate["id"],
            "original_goal_qualified": candidate["qualified"],
            "added_currencies": currencies,
            "currency_flow_qualified": qualifies,
            "goal_and_currency_flow_qualified": qualifies and candidate["qualified"],
        })
    return {
        "status": "synthetic_new_currency_gross_flow_audit",
        "candidate_results": candidates,
        "currency_flow_qualified_ids": eligible,
        "source_game_parity_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False,
        "caveat": (
            "Each newly added currency must exhibit positive retained production "
            "or reset reward AND positive actual purchase spending in the SAME "
            "declared synthetic policy. Initial balances, reset wipes and mere "
            "declaration do not qualify. This proves observed gross flow only, "
            "not usefulness, marginal effect, optimal prices, real-human timing "
            "or source-game parity. Existing currencies and edits are excluded."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    out = json.dumps(audit_added_currency_flows(spec), default=_json_safe,
                     ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(out, encoding="utf-8")
    else:
        print(out, end="")


if __name__ == "__main__":
    main()
