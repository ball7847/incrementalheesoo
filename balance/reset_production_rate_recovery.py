"""Observe recovery of DECLARED effective per-second rates after synthetic resets.

The rate is computed from current game model and milestone multipliers, after
rate softcaps, BEFORE currency hardcaps; not realized credited currency.
No dense tick-history storage: every evaluated tick checks still-open windows.
"""
from decimal import Decimal, Inexact, localcontext

from .engine import production


def effective_production_rates(economy, structure, state):
    with localcontext() as ctx:
        ctx.traps[Inexact] = False
        rates, softcapped = production(
            economy, state["balances"], state["action_levels"])
    for milestone_id, item in structure["milestones"].items():
        effect = item["effect"]
        if milestone_id in state["milestones"] and isinstance(effect, dict):
            rates[effect["currency"]] *= Decimal(effect["factor"])
    return rates, softcapped


def begin_rate_recovery(economy, structure, before_state, time, ident, count, kind):
    before, _ = effective_production_rates(economy, structure, before_state)
    return {
        "reset_id": ident, "reset_count": count, "reset_kind": kind,
        "reset_game_seconds": time,
        "observation_end_game_seconds": None,
        "observation_end_reason": None,
        "currencies": {
            key: {
                "currency": key,
                "pre_reset_effective_rate_per_second": rate,
                "first_post_reset_tick_effective_rate_per_second": None,
                "recovered_at_game_seconds": None,
                "recovery_duration_game_seconds": None,
                "observed_recovery_rate_per_second": None,
                "status": ("no_positive_pre_reset_rate_baseline" if rate <= 0
                           else "pending"),
                "right_censored": False,
                "source_game_parity_verified": False,
            } for key, rate in before.items()
        },
        "all_rates_from_same_synthetic_game_clock": True,
        "source_game_parity_verified": False,
    }


def observe_rate_recovery(window, time, current_rates):
    if window["observation_end_reason"] is not None:
        raise ValueError("Cannot observe after a reset window ends")
    if time < window["reset_game_seconds"]:
        raise ValueError("Recovery observation precedes reset")
    if set(current_rates) != set(window["currencies"]):
        raise ValueError("Rate currencies differ from reset baseline")
    for key, entry in window["currencies"].items():
        current = current_rates[key]
        if not isinstance(current, Decimal) or not current.is_finite() or current < 0:
            raise ValueError("Invalid post-reset production rate")
        if entry["first_post_reset_tick_effective_rate_per_second"] is None:
            entry["first_post_reset_tick_effective_rate_per_second"] = current
        if entry["status"] == "pending" and current >= entry["pre_reset_effective_rate_per_second"]:
            entry["status"] = "observed_recovered"
            entry["recovered_at_game_seconds"] = time
            entry["recovery_duration_game_seconds"] = time - window["reset_game_seconds"]
            entry["observed_recovery_rate_per_second"] = current


def end_rate_recovery(window, time, reason):
    if reason not in ("next_reset", "simulation_horizon"):
        raise ValueError("Invalid reset window end reason")
    if window["observation_end_reason"] is not None or time < window["reset_game_seconds"]:
        raise ValueError("Invalid or duplicate reset window ending")
    window["observation_end_game_seconds"] = time
    window["observation_end_reason"] = reason
    for entry in window["currencies"].values():
        if entry["status"] == "pending":
            entry["status"] = ("censored_by_next_reset" if reason == "next_reset"
                               else "right_censored_at_horizon")
            entry["right_censored"] = True
    return window
