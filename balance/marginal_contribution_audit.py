"""Bounded synthetic ablation deltas, not inferred causal or source-game value.

Every comparison uses the same declared policy and simulation horizon.
An invalid counterfactual and censored goal are never silently zeroed.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def audit_marginal_contributions(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Expected exactly one portfolio")
    portfolio = dict(spec["portfolio"])
    # Require ablation; don't silently report zero effect when the caller
    # disabled a counterfactual experiment.
    if portfolio.get("ablate", True) is not True:
        raise ValueError("Marginal audit requires ablate=true")
    report = evaluate_design_portfolio(portfolio)
    candidates = []
    for candidate in report["candidate_results"]:
        changes = []
        for entry in candidate["ablations"]:
            outcomes = []
            if entry["status"] != "evaluated":
                changes.append({
                    "group": entry["group"], "id": entry["id"],
                    "status": "invalid_counterfactual_dependency",
                    "diagnostic": entry.get("diagnostic"),
                    "policies": [], "observed_difference": None,
                    "all_policy_comparisons_available": False,
                })
                continue
            observed_any = False
            all_available = True
            for policy_id, delta in entry["comparison"].items():
                if delta is None:
                    all_available = False
                    outcomes.append({"policy": policy_id, "status": "not_evaluated",
                                     "terminal_balance_delta": None,
                                     "manual_attempt_delta": None,
                                     "automatic_action_delta": None,
                                     "goal_time_deltas": None})
                    continue
                goal_rows = delta["goal_time_deltas"]
                missing = any(g["delta"] is None for g in goal_rows)
                if missing:
                    all_available = False
                numerics = [delta["terminal_balance_delta"],
                            delta["manual_attempt_delta"],
                            delta["automatic_action_delta"]]
                numerics.extend(g["delta"] for g in goal_rows if g["delta"] is not None)
                changed = any(n != 0 for n in numerics)
                observed_any = observed_any or changed
                outcomes.append({
                    "policy": policy_id,
                    "status": "measured_change" if changed else
                              "partial_no_change_detected" if missing else
                              "no_change_detected",
                    "terminal_balance_delta": delta["terminal_balance_delta"],
                    "manual_attempt_delta": delta["manual_attempt_delta"],
                    "automatic_action_delta": delta["automatic_action_delta"],
                    "goal_time_deltas": goal_rows,
                })
            changes.append({
                "group": entry["group"], "id": entry["id"],
                "status": "measured_change" if observed_any else
                          "incomplete_comparison" if not all_available else
                          "no_change_detected",
                "diagnostic": None, "policies": outcomes,
                "observed_difference": observed_any if all_available else
                                       True if observed_any else None,
                "all_policy_comparisons_available": all_available,
            })
        candidates.append({
            "candidate_id": candidate["id"],
            "original_goal_qualified": candidate["qualified"],
            "ablation_results": changes,
        })
    return {
        "status": "synthetic_finite_horizon_marginal_audit",
        "candidates": candidates,
        "terminal_currency": report["terminal_currency"],
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "user_approved": False,
        "caveat": (
            "Deltas are full candidate minus candidate WITHOUT ONE change, "
            "using the same declared policies and finite synthetic horizon. "
            "Observed difference does not prove positive economic value or "
            "causality beyond this counterfactual specification. No measured "
            "difference is not proof of uselessness. Missing, censored, "
            "budget-limited and structurally invalid comparisons are not zero. "
            "This audit does not verify new currency flow or real-game parity."
        ),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    result = json.dumps(audit_marginal_contributions(spec), default=_json_safe,
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
