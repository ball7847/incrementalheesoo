"""Inspect whether each newly added structural object was actually exercised.

Qualification on growth goals is NOT proof that added content participated.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

MUST_OBSERVE = {
    "milestones": ("milestone",),
    "layers": ("layer_unlock",),
    "automations": ("automatic_action",),
    "resets": ("scheduled_reset", "automatic_reset"),
}
LIFECYCLE = {
    "milestones": ("milestone",),
    "layers": ("layer_unlock",),
    "automations": ("automation_unlock", "automation_purchase",
                    "automation_granted", "automation_activation",
                    "automatic_action"),
    "resets": ("scheduled_reset", "automatic_reset"),
}


def audit_added_content_coverage(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Coverage audit requires an exact portfolio")
    report = evaluate_design_portfolio(spec["portfolio"])
    results = []
    eligible = []
    for candidate in report["candidate_results"]:
        # An edited action/currency is not a new object. Existing structural
        # definitions are also deliberately excluded from coverage gating.
        changes = candidate["changes"]
        raw_base = spec["portfolio"]["scenario"]
        added = [c for c in changes
                 if c["group"] in MUST_OBSERVE and
                 c["id"] not in raw_base["structure"].get(c["group"], {})]
        events_by_policy = {
            key: value["observed_structural_events"]
            for key, value in candidate["policies"].items()
        }
        evidence = []
        for change in added:
            group, ident = change["group"], change["id"]
            stage_observations = []
            for policy_id, observed in events_by_policy.items():
                stages = [] if observed is None else [
                    event for event in LIFECYCLE[group]
                    if ident in observed.get(event, [])]
                stage_observations.append({
                    "policy_id": policy_id,
                    "status": "not_evaluated" if observed is None else
                              "exercised" if any(event in stages for event in MUST_OBSERVE[group]) else
                              "partially_observed" if stages else "not_observed_by_horizon",
                    "observed_stages": stages,
                })
            exercised = any(
                x["status"] == "exercised" for x in stage_observations)
            evidence.append({
                "group": group, "id": ident,
                "required_evidence": list(MUST_OBSERVE[group]),
                "observed_in_any_policy": exercised,
                "policies": stage_observations,
            })
        coverage_pass = all(x["observed_in_any_policy"] for x in evidence)
        eligible_flag = candidate["qualified"] and coverage_pass
        if eligible_flag:
            eligible.append(candidate)
        results.append({
            "candidate_id": candidate["id"],
            "original_goal_qualified": candidate["qualified"],
            "added_structural_objects": evidence,
            "added_content_coverage_qualified": coverage_pass,
            "goal_and_added_content_qualified": eligible_flag,
            "economic_changes_usage_audited": False,
        })
    # Pareto among candidates passing both tests. Do not replace/overwrite
    # the base portfolio recommendation; report a separately gated choice.
    frontier = [candidate for candidate in eligible if not any(
        other is not candidate and
        other["total_absolute_timing_error"] <= candidate["total_absolute_timing_error"] and
        other["worst_policy_terminal_balance"] >= candidate["worst_policy_terminal_balance"] and
        (other["total_absolute_timing_error"] < candidate["total_absolute_timing_error"] or
         other["worst_policy_terminal_balance"] > candidate["worst_policy_terminal_balance"])
        for other in eligible)]
    frontier.sort(key=lambda candidate: (
        candidate["total_absolute_timing_error"],
        -candidate["worst_policy_terminal_balance"], candidate["id"]))
    return {
        "status": "synthetic_added_structural_content_coverage",
        "original_recommended_id": report["recommended_id"],
        "coverage_recommended_id": frontier[0]["id"] if frontier else None,
        "coverage_frontier_ids": [r["id"] for r in frontier],
        "candidate_coverage": results,
        "original_game_parity_verified": False,
        "new_content_user_approved": False,
        "automatic_balance_ready": False,
        "caveat": (
            "For NEW milestone/layer/automation/reset objects only: requires "
            "milestone achieved, layer unlocked, automatic action actually "
            "executed, or reset actually performed under at least one declared "
            "policy. Unlock/purchase/activation alone does not count as executed "
            "automation. Existing-object edits and new currencies/actions are "
            "not audited for usefulness. No source-game or real-user parity."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    raw = json.loads(args.specification.read_text(encoding="utf-8"),
                     parse_float=Decimal)
    result = json.dumps(audit_added_content_coverage(raw), default=_json_safe,
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
