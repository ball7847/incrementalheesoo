"""Conservative next-boundary skipping for the synthetic structural runtime.

Only state-invariant linear production segments are eligible. Unsupported
rates/negative production do not jump; source games are NOT inferred here.
"""
from decimal import Decimal, Inexact, ROUND_FLOOR, localcontext

from .model import amount


def next_safe_structural_jump(*, state, structure, rates, step,
                              current_time, remaining_ticks,
                              reset_times, next_due,
                              checkpoint_times=(), manual_times=(),
                              caps=None, auto_purchase=True):
    """Return an integer number of steps, >=1, to the next *possible* event.

    Currency thresholds are tracked even if their associated AND predicate
    cannot currently be satisfied; extra evaluations are fine, skips over
    possible unlocks are not. The returned distance conservatively stops one
    tick before a calculated crossing if the quotient is not exact.
    """
    if not isinstance(remaining_ticks, int) or remaining_ticks < 1:
        raise ValueError("Remaining ticks must be positive")
    step, current_time = amount(step), amount(current_time)
    if not step:
        raise ValueError("Step must be positive")
    if any(rate < 0 for rate in rates.values()):
        return 1
    distance = remaining_ticks

    def stop_at(moment):
        nonlocal distance
        if moment <= current_time:
            distance = 1
            return
        ticks = (moment - current_time) / step
        if ticks != ticks.to_integral_value():
            raise ValueError("Event clock not aligned with tick grid")
        distance = min(distance, int(ticks))

    # Dynamic actions/resets are boundaries even if the automatic purchase
    # will fail: the attempt counter changes on every interval.
    for due in next_due.values():
        stop_at(due)
    for moment in reset_times:
        if moment > current_time:
            stop_at(moment)
    # Inspection boundaries must be evaluated even without economic events.
    for moment in checkpoint_times:
        if moment > current_time:
            stop_at(moment)
    # Direct human inputs are exogenous state changes, never skip over them.
    for moment in manual_times:
        if moment > current_time:
            stop_at(moment)

    thresholds = []
    for group in ("milestones", "layers", "automations", "resets"):
        for ident, obj in structure[group].items():
            if group == "milestones" and ident in state["milestones"]:
                continue
            if group == "layers" and ident in state["layers"]:
                continue
            # Ownership does not permanently satisfy the unlock predicate.
            # A paid automation may lose and regain its balance gate while
            # purchased; its later unlock event is still observable.
            for cond in obj["requires"]:
                if cond["type"] == "currency_at_least":
                    thresholds.append((cond["id"], Decimal(str(cond["value"]))))
            if group == "layers":
                for key, value in obj["cost"].items():
                    thresholds.append((key, Decimal(value)))
            if (group == "automations" and auto_purchase
                    and ident not in state["purchased_automations"]):
                for key, value in obj["cost"].items():
                    thresholds.append((key, Decimal(value)))
    # Cap transitions are observable events and can block later purchases or
    # otherwise unreachable milestone thresholds. Never skip their first tick.
    for key, limit in (caps or {}).items():
        if state["balances"][key] < limit:
            thresholds.append((key, limit))
    # Candidate is always <= the actual earliest threshold crossing.
    # Conservative -1 accounts for near-integer inexact divisions.
    for key, threshold in thresholds:
        balance = state["balances"][key]
        increment = rates[key] * step
        if increment <= 0 or balance >= threshold:
            continue
        with localcontext() as ctx:
            ctx.prec = max(ctx.prec, 100)
            ctx.traps[Inexact] = False
            quotient = (threshold - balance) / increment
            approximate_floor = int(quotient.to_integral_value(rounding=ROUND_FLOOR))
        safe = max(1, approximate_floor - 1)
        distance = min(distance, safe)
        if distance == 1:
            break
    return max(1, distance)
