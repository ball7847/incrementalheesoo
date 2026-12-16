"""Observed accepted-production recovery after synthetic resets.

Accepted credits exclude hardcap-discarded production. This is not an
instantaneous production-rate estimate: event-jump intervals are averaged and
a recovery is reported at the observed interval END, never backdated.
"""
from decimal import Decimal, Inexact, localcontext


def credited_interval_rate(accepted, interval):
    # Reporting must not change the exact-integer/trapped-inexact simulation.
    with localcontext() as context:
        context.traps[Inexact] = False
        return accepted / interval


def begin_credited_recovery(time, ident, count, kind, last_rates, currencies):
    rows = {}
    for key in currencies:
        previous = last_rates.get(key)
        rows[key] = {
            "pre_reset_last_interval_credited_rate": previous,
            "first_post_reset_interval_credited_rate": None,
            "recovered_at_interval_end_game_seconds": None,
            "recovery_duration_upper_bound_game_seconds": None,
            "status": ("unknown_pre_reset_interval" if previous is None
                       else "no_positive_pre_reset_credited_rate" if previous <= 0
                       else "pending"),
            "right_censored": False,
        }
    return {
        "reset_id": ident, "reset_count": count, "reset_kind": kind,
        "reset_game_seconds": time, "observation_end_game_seconds": None,
        "observation_end_reason": None, "currencies": rows,
        "interval_average_not_instantaneous": True,
        "source_game_parity_verified": False,
    }


def observe_credited_recovery(window, start, end, credited):
    if window["observation_end_reason"] is not None:
        raise ValueError("Credited recovery window is closed")
    if start < window["reset_game_seconds"] or end <= start:
        raise ValueError("Invalid credited recovery interval")
    if set(credited) != set(window["currencies"]):
        raise ValueError("Credited recovery currencies differ")
    rates = {}
    for key, amount in credited.items():
        if not isinstance(amount, Decimal) or not amount.is_finite() or amount < 0:
            raise ValueError("Invalid accepted production credit")
        rate = credited_interval_rate(amount, end - start)
        rates[key] = rate
        row = window["currencies"][key]
        if row["first_post_reset_interval_credited_rate"] is None:
            row["first_post_reset_interval_credited_rate"] = rate
        if row["status"] == "pending" and rate >= row["pre_reset_last_interval_credited_rate"]:
            row["status"] = "observed_recovered_by_interval_end"
            row["recovered_at_interval_end_game_seconds"] = end
            row["recovery_duration_upper_bound_game_seconds"] = end - window["reset_game_seconds"]
    return rates


def end_credited_recovery(window, time, reason):
    if reason not in ("next_reset", "simulation_horizon"):
        raise ValueError("Invalid credited recovery close reason")
    if window["observation_end_reason"] is not None or time < window["reset_game_seconds"]:
        raise ValueError("Invalid credited recovery window close")
    window["observation_end_game_seconds"] = time
    window["observation_end_reason"] = reason
    for row in window["currencies"].values():
        if row["status"] == "pending":
            row["status"] = ("censored_by_next_reset" if reason == "next_reset"
                             else "right_censored_at_horizon")
            row["right_censored"] = True
    return window
