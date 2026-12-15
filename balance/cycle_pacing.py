"""Auditable 3-5 consecutive synthetic Prestige cycles and pacing flags.

Each cycle is measured between actual reset events, and policies share the
same engine/configuration. Flag thresholds are diagnostic conventions supplied
by the caller, NOT proven optimal balance ranges.
"""
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING
from .experiments import configured_run
from .model import amount, integer, build_model


_POLICY_KEYS = {"mode", "priority", "activate_at", "requires",
                "manual_interval", "max_per_step", "action_earliest_at"}


def _run_policy(config, definition):
    if not isinstance(definition, dict) or set(definition) - (_POLICY_KEYS | {"name"}):
        raise ValueError("Unexpected policy setting")
    case = deepcopy(config)
    case["simulation"]["policy"] = {
        **case["simulation"].get("policy", {}),
        **{key: value for key, value in definition.items() if key != "name"}
    }
    return configured_run(case, record_samples=True)


def cycle_pacing_audit(config, definitions, *, prestige, currency, count=5,
                       slow_ratio="1.5", fast_ratio="0.67"):
    """Return measured policy cycle times and ratio-based diagnostic warnings.

    'fast' means a consecutive cycle duration / previous duration <= fast_ratio.
    'slow' means >= slow_ratio. Ratios only apply to observed positive intervals.
    A missing cycle is right-censored, never treated as zero or extrapolated.
    """
    integer(count, 3)
    if count > 5:
        raise ValueError("Audit supports three to five consecutive resets")
    slow = amount(slow_ratio)
    fast = amount(fast_ratio)
    if not 0 < fast < 1 < slow:
        raise ValueError("Expected 0 < fast_ratio < 1 < slow_ratio")
    model = build_model(config)
    if prestige not in model.prestiges or currency not in model.currencies:
        raise ValueError("Unknown prestige/currency identifier")
    policies = definitions.get("policies") if isinstance(definitions, dict) and set(definitions) == {"policies"} else None
    if not isinstance(policies, list) or not 2 <= len(policies) <= 4:
        raise ValueError("Expected 2 to 4 declared policies")
    names = [row.get("name") if isinstance(row, dict) else None for row in policies]
    if any(not isinstance(name, str) or not name.strip() for name in names) or len(set(names)) != len(names):
        raise ValueError("Distinct non-empty policy names required")

    duration = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if not step:
        raise ValueError("Simulation step must be positive")
    tick_count = (int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1) * len(policies)
    if tick_count > 120000:
        raise ValueError("Pacing audit exceeds 120000 sampled ticks")
    results = []
    for policy in policies:
        run = _run_policy(config, policy)
        events = [item for item in run["events"] if item["type"] == "prestige" and item["id"] == prestige]
        selected = events[:count]
        resets = [item["time"] for item in selected]
        intervals = [resets[0]] + [resets[i] - resets[i - 1] for i in range(1, len(resets))] if resets else []
        # Intervals[0] measures initial state -> first reset and is NOT
        # a reset-to-reset cycle, so acceleration flags begin at interval[2].
        ratios = [None]
        flags = []
        for i in range(1, len(intervals)):
            value = intervals[i] / intervals[i - 1] if intervals[i - 1] > 0 else None
            ratios.append(value)
            if i >= 2 and value is not None:
                if value <= fast:
                    flags.append({"cycle": i + 1, "kind": "accelerated_vs_previous_cycle",
                                  "ratio": value})
                elif value >= slow:
                    flags.append({"cycle": i + 1, "kind": "slowed_vs_previous_cycle",
                                  "ratio": value})
        samples = {row["time"]: row for row in run["samples"]}
        observed_rows = []
        for i, event in enumerate(selected):
            sample = samples[event["time"]]
            observed_rows.append({
                "occurrence": i + 1, "reset_time_game_seconds": event["time"],
                "since_previous_reset_game_seconds": intervals[i],
                "duration_ratio_to_previous": ratios[i],
                "reward": event["reward"],
                "currency_balance_post_actions": sample["balances"][currency],
                "currency_rate_post_actions_per_second": sample["rates"][currency],
            })
        results.append({
            "name": policy["name"], "observed_reset_count": len(selected),
            "requested_reset_count": count,
            "all_requested_resets_observed": len(selected) == count,
            "censored_from_occurrence": len(selected) + 1 if len(selected) < count else None,
            "observation_horizon_game_seconds": duration,
            "resets": observed_rows, "cycle_flags": flags,
            "engine_diagnostics": run["diagnostics"],
        })
    return {
        "prestige": prestige, "currency": currency, "requested_reset_count": count,
        "slow_ratio_threshold": slow, "fast_ratio_threshold": fast,
        "policies": results, "sample_phase": "post_actions_pre_production",
        "first_interval_basis": "start_to_first_reset; later intervals measured reset_to_reset",
        "flag_comparison_basis": "consecutive reset_to_reset intervals from third reset onward",
        "thresholds_are_user_diagnostic_conventions": True,
        "finite_policy_set_only": True, "original_runtime_verified": False,
        "automatic_balance_ready": False, "global_optimality_proven": False,
    }
