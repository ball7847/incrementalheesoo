"""Read-only recovery comparison of per-currency rates after synthetic prestige.

These are nominal effective model rates, not realized currency credit.
Unobserved recovery is right censored, never assigned a synthetic timestamp.
"""
import argparse
import json
from decimal import Decimal
from pathlib import Path

from .reset_design_audit import audit_reset_design
from .structural_scenario_cli import _json_safe


def audit_rate_recovery_portfolio(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Expected exactly a portfolio")
    report = audit_reset_design(spec)
    candidates = []
    for candidate in report["candidate_results"]:
        rows = []
        for policy in candidate["policies"]:
            windows = policy["production_rate_recovery"]
            if windows is None:
                rows.append({
                    "policy_id": policy["policy_id"], "status": policy["status"],
                    "reset_id": None, "reset_number": None, "currency": None,
                    "baseline_rate_per_second": None, "after_rate_per_second": None,
                    "recovered_at_game_seconds": None, "recovery_game_seconds": None,
                    "observation_end_game_seconds": None, "outcome": "policy_unavailable",
                })
                continue
            for window in windows:
                for currency, field in window["currencies"].items():
                    rows.append({
                        "policy_id": policy["policy_id"], "status": policy["status"],
                        "reset_id": window["reset_id"],
                        "reset_number": window["reset_count"], "currency": currency,
                        "baseline_rate_per_second": field["pre_reset_effective_rate_per_second"],
                        "after_rate_per_second": field["first_post_reset_tick_effective_rate_per_second"],
                        "recovered_at_game_seconds": field["recovered_at_game_seconds"],
                        "recovery_game_seconds": field["recovery_duration_game_seconds"],
                        "observation_end_game_seconds": window["observation_end_game_seconds"],
                        "outcome": field["status"],
                    })
            if not windows:
                rows.append({
                    "policy_id": policy["policy_id"], "status": policy["status"],
                    "reset_id": None, "reset_number": None, "currency": None,
                    "baseline_rate_per_second": None, "after_rate_per_second": None,
                    "recovered_at_game_seconds": None, "recovery_game_seconds": None,
                    "observation_end_game_seconds": None, "outcome": "no_reset_observed",
                })
        candidates.append({
            "candidate_id": candidate["candidate_id"],
            "goal_qualified": candidate["goal_qualified"],
            "rows": rows,
        })
    return {
        "status": "nominal_synthetic_production_rate_recovery_by_policy",
        "candidate_results": candidates,
        "source_game_parity_verified": False,
        "realized_credit_rate_recovery_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False,
        "caveat": (
            "Only observed effective nominal model rates after actual declared "
            "synthetic resets, not hardcap-limited realized credited currency "
            "and not original-game production. Recovery time is game seconds; "
            "unrecovered windows retain censor bounds. No human-play timing."
        ),
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    value=json.dumps(audit_rate_recovery_portfolio(raw),default=_json_safe,
                     ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(value,encoding="utf-8")
    else:print(value,end="")


if __name__=="__main__":
    main()
