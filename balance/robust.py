"""Audit a bounded numeric design grid against multiple complete policy outcomes.

Results are conditional on a user-created economy and finite sampled parameter
values. This is not cross-game calibration, global optimum, or safety approval.
"""
from decimal import Decimal, ROUND_CEILING

from .grid import apply_candidate, design_grid
from .policy_portfolio import policy_portfolio
from .model import amount, integer


def policy_robust_grid(config, goals, variations, policies, *,
                       max_candidates=36, max_total_ticks=120000):
    """Evaluate every sampled numeric candidate under every stated policy.

    Candidate rank favors meeting *all* deadlines across *all* policies;
    among same feasibility, smaller worst-case normalized timing error wins.
    """
    integer(max_candidates, 1)
    integer(max_total_ticks, 1)
    if max_candidates > 36 or max_total_ticks > 120000:
        raise ValueError("Robust audit maximum is 36 candidates and 120000 total ticks")
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Robust audit requires 2 to 4 policies")
    if not isinstance(variations, dict) or not 2 <= len(variations) <= 3:
        raise ValueError("Robust audit requires 2 to 3 parameter axes")
    count = 1
    for spec in variations.values():
        if not isinstance(spec, (list, tuple)) or len(spec) != 3:
            raise ValueError("Each axis must contain low, high and count")
        integer(spec[2], 2)
        count *= spec[2]
    if count > max_candidates:
        raise ValueError(f"Robust grid {count} exceeds {max_candidates} candidate limit")

    duration = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Simulation step must be positive")
    ticks_per_run = int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    estimated = count * (len(policies) + 1) * ticks_per_run
    if estimated > max_total_ticks:
        raise ValueError(f"Robust audit {estimated} estimated ticks exceeds {max_total_ticks}")

    # Existing grid validates axes, pointers, goals, and enumerates the finite
    # set. Its baseline policy is only used to generate numeric candidates.
    sampled = design_grid(config, goals, variations, max_candidates=max_candidates)
    rows = []
    for sample in sampled["candidates"]:
        case = apply_candidate(config, sample["values"])
        portfolio = policy_portfolio(case, policies, goals)
        goal_times = [row["goal_times"] for row in portfolio["policies"]]
        all_observed = all(all(item is not None for item in observed.values()) for observed in goal_times)
        all_deadlines = all(row["meets_all_deadlines"] for row in portfolio["policies"])
        scores = []
        for observed in goal_times:
            if all(value is not None for value in observed.values()):
                scores.append(sum(
                    (abs(value - amount(goals[key])) / amount(goals[key])
                     for key, value in observed.items()), Decimal(0)
                ))
            else:
                scores.append(None)
        worst_case = max(scores) if all_observed else None
        rows.append({
            "values": sample["values"],
            "all_policies_observed": all_observed,
            "all_policies_meet_deadlines": all_deadlines,
            "worst_case_normalized_timing_error": worst_case,
            "policy_goal_times": {row["name"]: row["goal_times"] for row in portfolio["policies"]},
            "policy_deadline_success": {row["name"]: row["meets_all_deadlines"]
                                        for row in portfolio["policies"]},
            "policy_timing_error": {row["name"]: score
                                   for row, score in zip(portfolio["policies"], scores)},
        })

    paths = tuple(variations)
    ranked = sorted(rows, key=lambda row: (
        not row["all_policies_meet_deadlines"],
        not row["all_policies_observed"],
        row["worst_case_normalized_timing_error"] if row["worst_case_normalized_timing_error"] is not None
            else Decimal("Infinity"),
        tuple(row["values"][path] for path in paths),
    ))
    feasible = sum(item["all_policies_meet_deadlines"] for item in ranked)
    return {
        "goal_seconds": {key: amount(value) for key, value in goals.items()},
        "parameter_axes": sampled["axes"],
        "candidate_count": len(ranked),
        "policy_count": len(policies),
        "policy_names": [item["name"] for item in policies],
        "estimated_max_total_ticks": estimated,
        "all_policy_feasible_candidate_count": feasible,
        "best_sample": ranked[0],
        "candidates": ranked,
        "ranking_rule": "all-policy deadline feasibility, then full observation, then worst policy normalized absolute timing error",
        "source_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
