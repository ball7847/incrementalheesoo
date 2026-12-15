"""Finite-grid investment cash-recovery audit for user-defined economies.

Compare two policies on the same deterministic economy and clock. Recovery is
defined as the first post-purchase sample where investor liquid balance meets
or exceeds the baseline liquid balance; the purchased asset is NOT liquidated.
This is not an original-game ROI certificate or a proof of optimal play.
"""
from copy import deepcopy
from decimal import ROUND_CEILING

from .experiments import configured_run
from .model import amount, build_model

_ALLOWED = {"mode", "priority", "activate_at", "requires", "manual_interval",
            "max_per_step", "action_earliest_at"}


def _run_variant(config, definition):
    if not isinstance(definition, dict) or set(definition) - _ALLOWED - {"name"}:
        raise ValueError("Unrecognized investment policy fields")
    cloned = deepcopy(config)
    cloned["simulation"]["policy"] = {
        **cloned["simulation"].get("policy", {}),
        **{k: v for k, v in definition.items() if k != "name"},
    }
    return configured_run(cloned, record_samples=True)


def investment_recovery(config, variants, action, currency):
    """Bounded two-policy cash comparison; no source provenance is inferred."""
    if not isinstance(variants, dict) or set(variants) != {"baseline", "investor"}:
        raise ValueError("Investment audit needs baseline and investor definitions")
    baseline, investor = variants["baseline"], variants["investor"]
    if not isinstance(baseline, dict) or not isinstance(investor, dict):
        raise ValueError("Both policies must be objects")
    if (not isinstance(baseline.get("name"), str)
            or not isinstance(investor.get("name"), str)
            or not baseline["name"].strip() or not investor["name"].strip()
            or baseline["name"] == investor["name"]):
        raise ValueError("Different non-empty policy names required")
    model = build_model(config)
    if action not in model.actions or currency not in model.currencies:
        raise ValueError("Unknown purchase action or currency")
    if currency not in model.actions[action].cost:
        raise ValueError("Recovery currency must be spent by selected action")
    horizon = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    if not step or (int((horizon / step).to_integral_value(rounding=ROUND_CEILING)) + 1) * 2 > 120000:
        raise ValueError("Investment audit exceeds 120000 total sampled ticks")
    left = _run_variant(config, baseline)
    right = _run_variant(config, investor)
    left_samples = left["samples"]
    right_samples = right["samples"]
    if [s["time"] for s in left_samples] != [s["time"] for s in right_samples]:
        raise ValueError("Policy sample clocks diverged")
    purchases = [e for e in right["events"]
                 if e["type"] == "purchase" and e["id"] == action]
    if not purchases:
        return {
            "status": "purchase_not_observed", "action": action, "currency": currency,
            "purchase_time_game_seconds": None, "paid_cost": None,
            "cash_recovery_time_game_seconds": None, "seconds_after_purchase": None,
            "censor_horizon_game_seconds": horizon, "original_runtime_verified": False,
            "automatic_balance_ready": False,
        }
    first = purchases[0]
    purchase_time = first["time"]
    cost_level = first["level"] - 1
    item = model.actions[action]
    scaling = max(0, cost_level - item.scaling_start) if item.scaling_start is not None else 0
    price = (item.cost[currency] * item.ratio ** cost_level
             * item.scaling_ratio ** scaling)
    by_left = {s["time"]: s for s in left_samples}
    by_right = {s["time"]: s for s in right_samples}
    previous_times = [t for t in by_right if t < purchase_time]
    pre = previous_times[-1] if previous_times else None
    initial_delta = (by_right[pre]["balances"][currency] -
                     by_left[pre]["balances"][currency]) if pre is not None else None
    rows = []
    recovered = None
    for t in by_right:
        if t < purchase_time:
            continue
        own = by_right[t]
        other = by_left[t]
        delta = own["balances"][currency] - other["balances"][currency]
        rate_delta = own["rates"][currency] - other["rates"][currency]
        rows.append({"game_seconds": t, "investor_balance": own["balances"][currency],
                     "baseline_balance": other["balances"][currency],
                     "investor_minus_baseline_cash": delta,
                     "investor_minus_baseline_rate": rate_delta})
        if recovered is None and delta >= 0:
            recovered = t
    # A nonnegative gap immediately after purchase is not necessarily a payback
    # if the investor already led before purchase. Do not imply isolated return.
    baseline_diverged_before_purchase = initial_delta is not None and initial_delta != 0
    resets = any(e["type"] == "prestige" and e["time"] >= purchase_time
                 for result in (left, right) for e in result["events"])
    return {
        "status": ("confounded_by_reset" if resets else
                   "cash_recovered_on_grid" if recovered is not None else
                   "not_recovered_within_horizon"),
        "action": action, "currency": currency,
        "baseline_policy": baseline["name"], "investor_policy": investor["name"],
        "purchase_time_game_seconds": purchase_time, "paid_cost": price,
        "cash_gap_before_purchase_at_previous_sample": initial_delta,
        "cash_gap_at_purchase": rows[0]["investor_minus_baseline_cash"],
        "rate_gap_at_purchase": rows[0]["investor_minus_baseline_rate"],
        "cash_recovery_time_game_seconds": None if resets else recovered,
        "seconds_after_purchase": None if resets or recovered is None else recovered - purchase_time,
        "censor_horizon_game_seconds": horizon,
        "baseline_diverged_before_purchase": baseline_diverged_before_purchase,
        "reset_present_after_purchase": resets,
        "other_policy_actions_may_confound": True,
        "sample_phase": "post_actions_pre_production",
        "rate_units": currency + "/game_second",
        "cash_gap_definition": "investor liquid balance minus baseline liquid balance, no asset liquidation",
        "rows": rows,
        "time_basis": "deterministic user-economy game seconds",
        "original_runtime_verified": False, "automatic_balance_ready": False,
        "global_optimality_proven": False,
    }
