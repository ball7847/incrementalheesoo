"""Opt-in fixed-tick runtime for hypothetical purchase-action automation.

Lifecycle events are separate: unlock, purchase, activation, execution.
Not a simulation of any specific original game's automatic purchasing semantics.
"""
from decimal import Decimal, Inexact, localcontext

from .engine import cost, production
from .model import amount, integer
from .structural_lifecycle import (
    apply_structure_event, eligible, new_structure_state, set_automation_active,
)


def run_automation_lifecycle(economy, structure, duration, step, *,
                             auto_purchase=True, auto_activate=True,
                             max_ticks=100000, max_events=100000):
    """Return complete synthetic fixed-step automation events and final state.

    A tick's order is milestone/layer closure, unlock, automation purchase,
    activation, due automatic action, then resource production. First action
    occurs after one full interval, never immediately upon activation.
    """
    duration, step = amount(duration), amount(step)
    integer(max_ticks, 1)
    integer(max_events, 1)
    if not isinstance(auto_purchase, bool) or not isinstance(auto_activate, bool):
        raise ValueError("Automation switches must be booleans")
    if step == 0:
        raise ValueError("Step must be positive")
    if structure["resets"]:
        raise ValueError("Reset scheduling is not implemented in automation runtime")
    if economy.boost_by_balance or any(
        c.cap is not None or (c.softcap_start is not None and c.softcap_power != 1)
        for c in economy.currencies.values()
    ):
        raise ValueError("Caps/softcaps/balance-dependent rates are unsupported")
    if any(action.requires for action in economy.actions.values()):
        raise ValueError("Legacy milestone-gated actions are not yet integrated")
    if set(structure["automations"]) & (set(economy.currencies) | set(economy.actions)):
        raise ValueError("Automation IDs collide with economy")
    with localcontext() as ctx:
        ctx.prec = economy.precision
        ctx.traps[Inexact] = True
        count = duration / step
        if count != count.to_integral_value():
            raise ValueError("Duration must be an integer number of ticks")
        ticks = int(count)
        if ticks > max_ticks:
            raise ValueError("Fixed-tick resource budget exceeded")
        for item in structure["automations"].values():
            interval = amount(item["interval"])
            count_interval = interval / step
            if count_interval != count_interval.to_integral_value():
                raise ValueError("Automation intervals must align to fixed tick")
        state = new_structure_state(
            balances={key: currency.initial for key, currency in economy.currencies.items()},
            action_levels={key: 0 for key in economy.actions})
        events = []
        unlocked = set()
        next_due = {}
        trigger_attempts = {}
        executed = {}

        def emit(time, kind, ident, **details):
            if len(events) >= max_events:
                raise ValueError("Event resource budget exceeded")
            events.append({"time": time, "type": kind, "id": ident, **details})

        for tick in range(ticks + 1):
            time = step * tick
            # Only flag-only milestone and layer unlocks; chain to fixed point.
            changed = True
            while changed:
                changed = False
                for kind, event_kind in (("milestones", "milestone"),
                                         ("layers", "layer_unlock")):
                    target = state["milestones"] if kind == "milestones" else state["layers"]
                    for ident, item in structure[kind].items():
                        if ident not in target and eligible(state, item["requires"]):
                            state = apply_structure_event(structure, state, kind, ident)
                            emit(time, event_kind, ident)
                            changed = True
            for ident, item in structure["automations"].items():
                if ident not in unlocked and eligible(state, item["requires"]):
                    unlocked.add(ident)
                    emit(time, "automation_unlock", ident)
            if auto_purchase:
                for ident, item in structure["automations"].items():
                    if ident not in unlocked or ident in state["purchased_automations"]:
                        continue
                    if all(state["balances"][key] >= Decimal(value)
                           for key, value in item["cost"].items()):
                        state = apply_structure_event(structure, state, "automations", ident)
                        emit(time, "automation_purchase", ident)
            if auto_activate:
                for ident in structure["automations"]:
                    if ident in state["purchased_automations"] and ident not in state["active_automations"]:
                        state = set_automation_active(structure, state, ident, True)
                        next_due[ident] = time + Decimal(structure["automations"][ident]["interval"])
                        emit(time, "automation_activation", ident)
            for ident, item in structure["automations"].items():
                if ident not in state["active_automations"] or time < next_due[ident]:
                    continue
                next_due[ident] += Decimal(item["interval"])
                trigger_attempts[ident] = trigger_attempts.get(ident, 0) + 1
                action_id = item["target"]
                action = economy.actions[action_id]
                level = state["action_levels"][action_id]
                if action.max_level is not None and level >= action.max_level:
                    continue
                prices = cost(action, level)
                if any(state["balances"][key] < value for key, value in prices.items()):
                    continue
                for key, value in prices.items():
                    state["balances"][key] -= value
                state["action_levels"][action_id] += 1
                executed[ident] = executed.get(ident, 0) + 1
                emit(time, "automatic_action", ident, target=action_id,
                     level=state["action_levels"][action_id])
            if tick == ticks:
                break
            rates, softcapped = production(economy, state["balances"], state["action_levels"])
            if softcapped:
                raise ValueError("Dynamic softcap prevents this runtime")
            for key in economy.currencies:
                state["balances"][key] += rates[key] * step

        return {
            "duration": duration, "step": step,
            "events": events, "state": state,
            "unlocked_automations": unlocked,
            "trigger_attempts": trigger_attempts,
            "executed_actions": executed,
            "automation_manual_actions_replaced": sum(executed.values()),
            "tick_evaluations": ticks + 1,
            "evaluation_mode": "fixed_tick_synthetic",
            "source_game_parity_verified": False,
            "automatic_balance_ready": False,
        }
