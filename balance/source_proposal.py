"""Assistant-facing scoped balance proposal with evidence and change minimization.

Source mapping establishes only literal numbers, not engine equivalence.
The proposal is ranked over a finite candidate grid under declared policies.
"""
from decimal import Decimal, ROUND_CEILING

from .source_literals import source_pinned_economy
from .target_windows import target_window_design
from .policy_portfolio import policy_portfolio
from .cycle_pacing import cycle_pacing_audit
from .grid import apply_candidate
from .model import amount, build_model


def _read_pointer(config, pointer):
    current = config
    for part in pointer[1:].split("/"):
        current = current[part.replace("~1", "/").replace("~0", "~")]
    return amount(current)


def source_backed_proposal(config, specification, manifest, *, source_root,
                           verify_half_step=False, max_candidates=36,
                           max_total_ticks=240000):
    """Return original literal audit, baseline, ranked revisions and replay.

    The most conservative *qualified sampled candidate* minimizes sum of
    absolute relative changes vs starting parameters (baseline zero uses
    absolute value and gets a separate zero_baseline marker). Tie-breakers
    favor lower worst time error and then the existing deterministic rank.
    """
    provenance = source_pinned_economy(config, manifest, source_root=source_root)
    if not isinstance(specification, dict) or set(specification) != {
            "goals", "policies", "variations", "relative_tolerance", "cycle_audit"}:
        raise ValueError("Proposal needs the full integrated design specification")
    variations = specification["variations"]
    if not isinstance(variations, dict) or not 2 <= len(variations) <= 3:
        raise ValueError("Expected two or three adjustable numeric parameters")
    mapped = {row["pointer"] for row in provenance["mapping"]}
    if set(variations) - mapped:
        raise ValueError("Every adjustable value must be pinned to a source literal")
    parsed = {}
    for pointer, axis in variations.items():
        if not isinstance(axis, list) or len(axis) != 3:
            raise ValueError("Parameter axis must be [lower,upper,count]")
        parsed[pointer] = tuple(axis)
    audit = specification["cycle_audit"]
    if not isinstance(audit, dict) or not {"prestige", "currency"} <= set(audit):
        raise ValueError("Cycle audit needs prestige and currency")
    model = build_model(config)
    if audit["prestige"] not in model.prestiges or audit["currency"] not in model.currencies:
        raise ValueError("Unknown audited prestige/currency")
    count = audit.get("count", 5)
    if not type(count) is int or count not in (3, 4, 5):
        raise ValueError("Cycle count must be 3, 4 or 5")
    fast, slow = amount(audit.get("fast_ratio", "0.67")), amount(audit.get("slow_ratio", "1.5"))
    if not 0 < fast < 1 < slow:
        raise ValueError("Expected 0 < fast_ratio < 1 < slow_ratio")
    policies = specification["policies"]
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Expected 2-4 policies")
    duration, step = amount(config["simulation"]["duration"]), amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Simulation step must be positive")
    extra_ticks = (int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1) * (
        2 * len(policies))
    if extra_ticks > 120000:
        raise ValueError("Baseline and replay workload exceeds 120000 sampled ticks")
    if (type(max_total_ticks) is not int or max_total_ticks <= extra_ticks
            or max_total_ticks > 240000):
        raise ValueError("Invalid combined proposal tick budget")
    search = target_window_design(
        config, specification["goals"], parsed, policies,
        tolerance=specification["relative_tolerance"],
        verify_half_step=verify_half_step,
        max_candidates=max_candidates,
        max_total_ticks=max_total_ticks - extra_ticks,
    )
    baseline_portfolio = policy_portfolio(config, policies, specification["goals"])
    origins = {pointer: _read_pointer(config, pointer) for pointer in variations}
    source_rows = {row["pointer"]: row for row in provenance["mapping"]}
    scored = []
    for row in search["candidates"]:
        changes = []
        total = Decimal(0)
        changed = 0
        for pointer, new in row["values"].items():
            old = origins[pointer]
            difference = new - old
            if difference:
                changed += 1
            score = abs(difference) / old if old else abs(difference)
            total += score
            changes.append({
                "pointer": pointer, "source_symbol": source_rows[pointer]["source_symbol"],
                "source_line": source_rows[pointer]["line"],
                "source_original_literal": source_rows[pointer]["source_literal"],
                "old": old, "proposed": new,
                "absolute_delta": difference,
                "relative_delta": difference / old if old else None,
                "zero_baseline": old == 0,
                "change_score": score,
            })
        qualified = row["all_policies_within_target_windows"] and (
            not verify_half_step or row["all_half_step_policies_within_target_windows"])
        scored.append({
            "values": row["values"], "changes": changes,
            "changed_parameter_count": changed,
            "total_normalized_change_score": total,
            "qualified_for_declared_targets": qualified,
            "worst_relative_time_error": row["worst_policy_goal_relative_absolute_error"],
            "policy_goal_results": row["policy_results"],
            "half_step_policy_results": row["half_step_policy_results"],
        })
    # Prioritize source-preserving modifications *among passing candidates*.
    ranked = sorted(scored, key=lambda row: (
        not row["qualified_for_declared_targets"],
        row["total_normalized_change_score"],
        row["worst_relative_time_error"] if row["worst_relative_time_error"] is not None
        else Decimal("Infinity"),
        tuple(row["values"][pointer] for pointer in variations),
    ))
    winners = [row for row in ranked if row["qualified_for_declared_targets"]]
    chosen = winners[0] if winners else None
    selected_cycle = None
    if chosen:
        economy = apply_candidate(config, chosen["values"])
        selected_cycle = cycle_pacing_audit(
            economy, {"policies": policies},
            prestige=audit["prestige"], currency=audit["currency"],
            count=count, fast_ratio=fast, slow_ratio=slow)
    return {
        "status": "qualified_proposal" if chosen else "no_qualified_proposal",
        "source_evidence": provenance,
        "baseline_policy_goals": baseline_portfolio,
        "goals_game_seconds": search["target_times_game_seconds"],
        "target_windows_game_seconds": search["target_windows_game_seconds"],
        "candidate_count": search["candidate_count"],
        "qualified_candidate_count": len(winners),
        "selected_proposal": chosen,
        "candidate_rankings": ranked,
        "selected_cycle_audit": selected_cycle,
        "selected_economy_config": apply_candidate(config, chosen["values"]) if chosen else None,
        "estimated_max_simulated_ticks_including_baseline_and_audit":
            search["estimated_max_total_ticks"] + extra_ticks,
        "ranking_contract": "minimum summed absolute relative source-value change among qualified finite samples; zero old uses absolute change; then worst time error",
        "selection_scope": "declared game model, finite candidate axes, requested goals and policies",
        "source_literals_only_not_game_equivalence": True,
        "no_unsupported_formula_inference": True,
        "original_runtime_verified": False,
        "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
