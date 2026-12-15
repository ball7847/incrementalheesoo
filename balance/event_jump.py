"""Conservative fixed-rate, fixed-tick event jumping.

A caller must provide rates that stay constant throughout the proposed interval.
This module does not infer that condition from source games or replace Simulation.run.
Unsupported dynamic systems must remain on the fixed-step path.
"""
from decimal import Decimal, ROUND_CEILING, localcontext


def _decimal(value, *, nonnegative=True):
    if isinstance(value, bool) or not isinstance(value, (int, str, Decimal)):
        raise ValueError("Use an integer, decimal string, or Decimal (not float/bool)")
    try:
        number = Decimal(value)
    except Exception as exc:
        raise ValueError("Invalid decimal input") from exc
    if not number.is_finite() or (nonnegative and number < 0):
        raise ValueError("Expected a finite nonnegative decimal")
    return number


def _state(balances, rates, caps):
    if not isinstance(balances, dict) or not balances:
        raise ValueError("Balances must be a nonempty mapping")
    if not isinstance(rates, dict) or set(rates) != set(balances):
        raise ValueError("Rates must cover exactly the same currencies")
    if not isinstance(caps, dict) or set(caps) - set(balances):
        raise ValueError("Unknown cap currency")
    b = {key: _decimal(value) for key, value in balances.items()}
    r = {key: _decimal(value) for key, value in rates.items()}
    c = {key: _decimal(value) for key, value in caps.items()}
    if any(not isinstance(key, str) or not key for key in b):
        raise ValueError("Currency identifiers must be nonempty strings")
    if any(b[key] > limit for key, limit in c.items()):
        raise ValueError("Starting balance exceeds a cap")
    return b, r, c


def jump_to_next_event(balances, rates, event_requirements, step, *,
                       caps=None, max_ticks=None):
    """Return a single exact fixed-tick jump to the earliest reachable event.

    event_requirements maps event IDs to {currency: required_balance}.
    Each event requires all of its currency thresholds. An event may be ready
    at tick zero. If nothing is reachable within max_ticks, advance to that
    horizon with an empty event list; without a horizon, report no jump.

    The returned state is computed from the *initial* balances and immutable
    constant rates, never by repeatedly rounding intermediate ticks.
    No automatic purchases, milestone effects, resets, or unlock transitions
    are executed; the caller processes events in its original priority order.
    """
    if caps is None:
        caps = {}
    b, r, c = _state(balances, rates, caps)
    dt = _decimal(step)
    if dt == 0:
        raise ValueError("Step must be positive")
    if not isinstance(event_requirements, dict):
        raise ValueError("Event requirements must be a mapping")
    if max_ticks is not None and (
        isinstance(max_ticks, bool) or not isinstance(max_ticks, int)
        or max_ticks < 0
    ):
        raise ValueError("max_ticks must be a nonnegative integer")

    with localcontext() as ctx:
        ctx.prec = 100
        increments = {key: r[key] * dt for key in b}
        arrivals = {}
        for event_id, requirements in event_requirements.items():
            if not isinstance(event_id, str) or not event_id:
                raise ValueError("Event ID must be a nonempty string")
            if not isinstance(requirements, dict) or not requirements:
                raise ValueError("Each event must require at least one currency")
            if set(requirements) - set(b):
                raise ValueError("Event references an unknown currency")
            needed_ticks = 0
            reachable = True
            for key, target_value in requirements.items():
                target = _decimal(target_value)
                if target <= b[key]:
                    continue
                if (key in c and target > c[key]) or increments[key] == 0:
                    reachable = False
                    break
                count = int(((target - b[key]) / increments[key]).to_integral_value(
                    rounding=ROUND_CEILING))
                # Verify the candidate around the boundary; Decimal division
                # can round when the quotient has more digits than context.
                while b[key] + increments[key] * count < target:
                    count += 1
                while count > 0 and b[key] + increments[key] * (count - 1) >= target:
                    count -= 1
                needed_ticks = max(needed_ticks, count)
            if reachable:
                arrivals[event_id] = needed_ticks

        earliest = min(arrivals.values()) if arrivals else None
        if max_ticks is None:
            if earliest is None:
                return {"ticks": None, "elapsed": None, "balances": None,
                        "ready_events": [], "status": "unreachable"}
            ticks = earliest
        else:
            ticks = max_ticks if earliest is None else min(earliest, max_ticks)
        updated = {
            key: str(min(b[key] + increments[key] * ticks, c[key])
                     if key in c else b[key] + increments[key] * ticks)
            for key in b
        }
        ready = sorted(key for key, tick in arrivals.items() if tick == ticks)
        return {"ticks": ticks, "elapsed": str(dt * ticks),
                "balances": updated, "ready_events": ready,
                "status": "event" if ready else "horizon"}
