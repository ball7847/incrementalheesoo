"""Opt-in event-jump runner for *strictly constant-rate idle* balance models.

Designed to compare milestone times with balance.engine.run.  Unsupported models
raise ValueError instead of silently giving incorrect fast-path answers.
"""
from decimal import Decimal, Inexact, localcontext

from .engine import Policy, Simulation, production
from .event_jump import jump_to_next_event
from .model import ZERO, amount, integer


def run_fast_idle(model, policy, duration, step, *, max_events=100000):
    """Return a bounded source-model milestone trace with O(events), not O(ticks).

    Exact-parity domain: idle policy, no balance-dependent production, no
    effective softcaps, exact Decimal arithmetic at model precision,
    complete uniform ticks.  No original game runtime parity is asserted.
    """
    duration, step = amount(duration), amount(step)
    integer(max_events, 1)
    if not step:
        raise ValueError("Step must be positive")
    if policy.mode != "idle":
        raise ValueError("Fast idle runner does not execute actions or prestiges")
    if model.boost_by_balance:
        raise ValueError("Balance-dependent production requires fixed-tick fallback")
    if any(c.softcap_start is not None and c.softcap_power != 1
           for c in model.currencies.values()):
        raise ValueError("Effective softcaps require fixed-tick fallback")
    if (policy.requires is not None or policy.action_earliest_at
            or amount(policy.activate_at) != ZERO
            or policy.priority):
        # In idle mode policy.priority cannot act, but reject it to avoid
        # misrepresenting the policy used for this opt-in fast lane.
        raise ValueError("Only an unconditioned empty-priority idle policy is supported")
    with localcontext() as ctx:
        ctx.prec = model.precision
        ctx.traps[Inexact] = True
        ticks_decimal = duration / step
        if ticks_decimal != ticks_decimal.to_integral_value():
            raise ValueError("Duration must be an integer number of ticks")
        ticks = int(ticks_decimal)
        if ticks < 0:
            raise ValueError("Negative duration")
        state = Simulation(model, policy, "current_balance")
        initial_rates, softcapped = production(model, state.balances, state.levels)
        if softcapped:
            raise ValueError("Softcap prevents safe fast jumping")
        # Preflight full-horizon value at *model precision*. If multiplication
        # or accumulation rounds, the fast path cannot prove source-run parity.
        for key, balance in state.balances.items():
            end = balance + initial_rates[key] * duration
            if not end.is_finite():
                raise ValueError("Nonfinite horizon balance")
        time = ZERO
        remaining = ticks
        passes = 0
        caps = {key: c.cap for key, c in model.currencies.items() if c.cap is not None}

        def record_caps(at):
            now = {key for key, limit in caps.items()
                   if state.balances[key] >= limit}
            for key in sorted(now - state.capped):
                state.events.append({"time": at, "type": "hardcap", "id": key})
            state.capped = now

        state.milestones(time)
        record_caps(time)
        while remaining:
            candidates = {}
            for ident, milestone in model.milestones.items():
                if ident in state.achieved or not set(milestone.requires) <= state.achieved.keys():
                    continue
                if milestone.currency is None:
                    # Action levels are fixed at zero in idle mode.
                    continue
                candidates[ident] = {milestone.currency: milestone.threshold}
            # Reaching a hardcap is an event even without any milestone.
            # The baseline reports it on the *first* reached tick, once.
            for key, limit in caps.items():
                if state.balances[key] >= limit:
                    continue
                marker = "__cap_boundary__:" + key
                if marker in model.milestones:
                    raise ValueError("Hardcap event marker collides with milestone ID")
                candidates[marker] = {key: limit}
            # Threshold division may be inexact (e.g. 2 / 0.75);
            # event_jump verifies the rounded candidate against both sides
            # of the boundary. Keep exact traps for actual balance updates.
            with localcontext() as boundary_ctx:
                boundary_ctx.traps[Inexact] = False
                outcome = jump_to_next_event(
                    state.balances, initial_rates, candidates, step,
                    caps=caps, max_ticks=remaining)
            distance = outcome["ticks"]
            if distance is None or distance <= 0:
                raise ValueError("Nonprogressing event jump")
            # Recompute at model precision and reject any rounding here.
            for key in state.balances:
                value = state.balances[key] + initial_rates[key] * step * distance
                state.balances[key] = min(value, caps[key]) if key in caps else value
            time += step * distance
            remaining -= distance
            if outcome["status"] == "event":
                state.milestones(time)
                record_caps(time)
                passes += 1
                if passes > max_events:
                    raise ValueError("Event budget exhausted")
        # Fixed-step run evaluates the terminal time before returning.
        state.milestones(time)
        for key, milestone in model.milestones.items():
            if key in state.achieved:
                continue
            currency = (model.currencies[milestone.currency]
                        if milestone.currency is not None else None)
            issue = ("cap_below_threshold" if currency is not None
                     and currency.cap is not None and currency.cap < milestone.threshold
                     else "target_not_reached")
            state.diagnostics.append({"id": key, "type": issue})
        if not any(initial_rates.values()) and not state.achieved:
            state.diagnostics.append({"type": "zero_final_production"})
        return {
            "duration": duration, "step": step,
            "mode": "idle", "milestones": state.achieved,
            "levels": state.levels, "events": state.events,
            "balances": state.balances,
            "rates": initial_rates, "diagnostics": state.diagnostics,
            "fixed_ticks_avoided": max(0, ticks - passes),
            "jump_count": passes + int(ticks > 0),
            "evidence": "synthetic_constant_rate_only",
            "automatic_balance_ready": False,
        }
