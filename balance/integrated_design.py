"""Integrated finite candidate search followed by source-independent reset audit.

Pipeline: goal-time inverse search -> qualified candidate -> 3-5-cycle audit.
No cycle assertion is made for an unqualified candidate. This is deterministic
user-economy design evidence, never original-game parity or auto-balance approval.
"""
from decimal import Decimal, ROUND_CEILING

from .target_windows import target_window_design
from .cycle_pacing import cycle_pacing_audit
from .grid import apply_candidate
from .model import amount, integer, build_model


def integrated_design_report(config, specification, *, verify_half_step=False,
                             max_candidates=36, max_total_ticks=240000):
    if not isinstance(specification, dict) or set(specification) != {
            "goals", "policies", "variations", "relative_tolerance", "cycle_audit"}:
        raise ValueError("Integrated design specification requires goals, policies, variations, relative_tolerance, cycle_audit")
    audit = specification["cycle_audit"]
    if not isinstance(audit, dict) or set(audit) - {
            "prestige", "currency", "count", "fast_ratio", "slow_ratio"}:
        raise ValueError("Invalid cycle_audit contract")
    if not {"prestige", "currency"} <= set(audit):
        raise ValueError("Cycle audit must declare prestige and currency")
    count = audit.get("count", 5)
    integer(count, 3)
    if count > 5:
        raise ValueError("Only three to five reset events are supported")
    model = build_model(config)
    if audit["prestige"] not in model.prestiges or audit["currency"] not in model.currencies:
        raise ValueError("Cycle audit references unknown prestige or currency")
    # Validate the diagnostic conventions even when no design qualifies, so
    # callers never receive a misleading 'valid' specification.
    fast = amount(audit.get("fast_ratio", "0.67"))
    slow = amount(audit.get("slow_ratio", "1.5"))
    if not 0 < fast < 1 < slow:
        raise ValueError("Expected 0 < fast_ratio < 1 < slow_ratio")

    axes = specification["variations"]
    if not isinstance(axes, dict):
        raise ValueError("Variations must be JSON Pointer to [low, high, count]")
    parsed = {}
    for pointer, axis in axes.items():
        if not isinstance(axis, list) or len(axis) != 3:
            raise ValueError("Each variation must contain [low, high, count]")
        parsed[pointer] = tuple(axis)

    horizon = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if step == 0:
        raise ValueError("Step must be positive")
    policies = specification["policies"]
    # Reserve extra work for a single post-selection cycle audit, beyond
    # target_windows' own worst-case tick budget.
    if not isinstance(policies, list):
        raise ValueError("Policies must be a list")
    cycle_ticks = (int((horizon / step).to_integral_value(rounding=ROUND_CEILING)) + 1) * len(policies)
    if cycle_ticks > 120000:
        raise ValueError("Cycle audit exceeds 120000 sampled ticks")
    integer(max_total_ticks, 1)
    if max_total_ticks > 240000 or cycle_ticks >= max_total_ticks:
        raise ValueError("Total integrated budget must contain room for cycle audit")
    search = target_window_design(
        config, specification["goals"], parsed, policies,
        tolerance=specification["relative_tolerance"],
        max_candidates=max_candidates,
        max_total_ticks=max_total_ticks - cycle_ticks,
        verify_half_step=verify_half_step,
    )
    qualified = search["best_qualified_sample"]
    if qualified is None:
        return {
            "status": "no_qualified_candidate",
            "candidate_search": search,
            "selected_economy_parameters": None,
            "cycle_audit": None,
            "cycle_audit_skipped_reason": "no_candidate_satisfied_all_policy_target_windows",
            "estimated_max_total_ticks_including_cycle_reservation":
                search["estimated_max_total_ticks"] + cycle_ticks,
            "original_runtime_verified": False,
            "automatic_balance_ready": False, "global_optimality_proven": False,
        }
    economy = apply_candidate(config, qualified["values"])
    cycle = cycle_pacing_audit(
        economy, {"policies": policies},
        prestige=audit["prestige"], currency=audit["currency"],
        count=count, fast_ratio=fast, slow_ratio=slow,
    )
    return {
        "status": "qualified_candidate_audited",
        "candidate_search": search,
        "selected_economy_parameters": qualified["values"],
        "cycle_audit": cycle,
        "cycle_audit_skipped_reason": None,
        "estimated_max_total_ticks_including_cycle_reservation":
            search["estimated_max_total_ticks"] + cycle_ticks,
        "all_cycle_policies_observed_requested_resets":
            all(row["all_requested_resets_observed"] for row in cycle["policies"]),
        "candidate_is_valid_only_for_declared_goals_and_policies": True,
        "original_runtime_verified": False,
        "automatic_balance_ready": False, "global_optimality_proven": False,
    }
