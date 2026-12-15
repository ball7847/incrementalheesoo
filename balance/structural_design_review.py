"""Read-only gate combining content coverage, static prerequisites, and replay.

All inputs and outputs are synthetic; approval and source parity remain false.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_content_coverage import audit_added_content_coverage
from .added_action_usage_audit import audit_added_action_usage
from .added_currency_flow_audit import audit_added_currency_flows
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_design_package import export_structural_design
from .structural_dependency_audit import audit_structural_dependencies
from .structural_design_package_audit import audit_exported_structure
from .structural_scenario_cli import _json_safe


def review_structural_design(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Expected exactly one synthetic design portfolio")
    coverage = audit_added_content_coverage(spec)
    actions = audit_added_action_usage(spec)
    currencies = audit_added_currency_flows(spec)
    eligible = {row["candidate_id"] for row in coverage["candidate_coverage"]
                if row["goal_and_added_content_qualified"]}
    eligible.intersection_update(actions["actions_coverage_qualified_ids"])
    eligible.intersection_update(currencies["currency_flow_qualified_ids"])
    # Rank the intersection, not the independent frontiers: a dominated
    # candidate may be the only one satisfying both coverage contracts.
    report = evaluate_design_portfolio(spec["portfolio"])
    candidates = [row for row in report["candidate_results"] if row["id"] in eligible]
    candidates.sort(key=lambda row: (row["total_absolute_timing_error"],
                                    -row["worst_policy_terminal_balance"], row["id"]))
    selected = candidates[0]["id"] if candidates else None
    exported = export_structural_design({**spec, "selected_id": selected}) if selected else None
    package = exported["package"] if exported else None
    if package is None:
        return {
            "status": "no_candidate_passes_content_and_timing_gates",
            "selected_id": None,
            "package": None,
            "coverage_audit": coverage,
            "action_usage_audit": actions,
            "currency_flow_audit": currencies,
            "dependency_audit": None, "replay_audit": None,
            "ready_for_user_review": False,
            "user_approved": False, "applied": False,
            "original_game_parity_verified": False,
        }
    dependency = audit_structural_dependencies({"scenario":package["scenario"]})
    replay = audit_exported_structure({
        "status":"qualified_synthetic_design_export",
        "package":package,
        "user_approved":False, "applied":False})
    cycles = dependency["cycles"]
    pass_gate = not cycles and replay["matched"]
    return {
        "status": "synthetic_design_reviewable" if pass_gate
                  else "synthetic_design_blocked_by_dependency_or_replay",
        "selected_id": exported["selected_id"],
        "package": package if pass_gate else None,
        "coverage_audit": coverage,
            "action_usage_audit": actions,
            "currency_flow_audit": currencies,
        "dependency_audit": dependency,
        "replay_audit": replay,
        "ready_for_user_review": pass_gate,
        "user_approved": False, "applied": False,
        "original_game_parity_verified": False,
        "caveat":(
            "Passing means a bounded synthetic candidate met timing goals, "
            "every newly added action was purchased, every new currency circulated (inflow and purchase spending), and every newly added structural object was observed executing in "
            "at least one declared policy, no static prerequisite cycles were "
            "reported, and export replay matched. It does NOT prove usefulness "
            "of actions or currencies, original-game parity, optimality, "
            "human real-time completion, or user approval."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    src=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    payload=json.dumps(review_structural_design(src),default=_json_safe,
                       ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(payload,encoding="utf-8")
    else:print(payload,end="")

if __name__ == "__main__":
    main()
