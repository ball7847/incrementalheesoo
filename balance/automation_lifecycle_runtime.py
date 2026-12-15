"""Opt-in fixed-tick runtime for hypothetical purchase-action automation.

Lifecycle events are separate: unlock, purchase, activation, execution.
Not a simulation of any specific original game's automatic purchasing semantics.
"""
from copy import deepcopy
from decimal import Decimal, Inexact, localcontext

from .engine import cost, production
from .model import amount, integer
from .structural_event_jump import next_safe_structural_jump
from .structural_lifecycle import (
    apply_structure_event, eligible, new_structure_state, set_automation_active,
)


def run_automation_lifecycle(economy, structure, duration, step, *,
                             auto_purchase=True, auto_activate=True,
                             reset_schedule=None,
                             max_ticks=100000, max_events=100000,
                             accelerated=False, max_evaluations=None,
                             checkpoint_times=None,
                             manual_action_schedule=None):
    """Return complete synthetic fixed-step automation events and final state.

    Tick order: milestone/layer closure, explicitly scheduled resets,
    milestone/layer re-evaluation, automation unlock, purchase, activation,
    due automatic action, then production. No reset is inferred.
    First automatic action occurs after one full interval from activation.
    """
    duration, step = amount(duration), amount(step)
    integer(max_ticks, 1)
    integer(max_events, 1)
    if max_evaluations is None:
        max_evaluations = max_ticks + 1
    integer(max_evaluations, 1)
    if not isinstance(accelerated, bool):
        raise ValueError("accelerated must be a boolean")
    if not isinstance(auto_purchase, bool) or not isinstance(auto_activate, bool):
        raise ValueError("Automation switches must be booleans")
    if step == 0:
        raise ValueError("Step must be positive")
    if reset_schedule is None:
        if structure["resets"]:
            raise ValueError("Reset definitions require an explicit reset schedule")
        reset_schedule = []
    if not isinstance(reset_schedule, list) or len(reset_schedule) > 1000:
        raise ValueError("Reset schedule must be a list of at most 1000 events")
    # State-dependent production cannot safely cross ticks with a linear
    # event-jump projection. Allow it in fixed ticks; hybrid falls back.
    nonlinear_rates = bool(economy.boost_by_balance) or any(
        c.softcap_start is not None and c.softcap_power != 1
        for c in economy.currencies.values()
    )
    if any(action.requires for action in economy.actions.values()):
        raise ValueError("Legacy milestone-gated actions are not yet integrated")
    if set(structure["automations"]) & (set(economy.currencies) | set(economy.actions)):
        raise ValueError("Automation IDs collide with economy")
    with localcontext() as ctx:
        ctx.prec = economy.precision
        ctx.traps[Inexact] = True
        if duration % step != 0:
            raise ValueError("Duration must be an integer number of ticks")
        ticks = int(duration // step)
        if ticks > max_ticks:
            raise ValueError("Fixed-tick resource budget exceeded")
        for item in structure["automations"].values():
            interval = amount(item["interval"])
            if interval % step != 0:
                raise ValueError("Automation intervals must align to fixed tick")
        if checkpoint_times is None:
            checkpoint_times = []
        if not isinstance(checkpoint_times, list) or len(checkpoint_times) > 100:
            raise ValueError("At most 100 explicit checkpoint times are supported")
        checkpoint_moments = [amount(item) for item in checkpoint_times]
        if (len(checkpoint_moments) != len(set(checkpoint_moments))
                or any(t > duration or t % step != 0 for t in checkpoint_moments)
                or checkpoint_moments != sorted(checkpoint_moments)):
            raise ValueError("Checkpoint times must be sorted, unique, in horizon and on tick")
        checkpoint_set = set(checkpoint_moments)
        checkpoint_snapshots = []
        scheduled = {}
        previous_time = None
        for row in reset_schedule:
            if not isinstance(row, dict) or set(row) != {"time", "id"}:
                raise ValueError("Reset events require exact time and id fields")
            moment = amount(row["time"])
            ident = row["id"]
            if ident not in structure["resets"] or moment > duration or moment % step != 0:
                raise ValueError("Reset must be known, inside horizon and on a tick")
            if previous_time is not None and moment < previous_time:
                raise ValueError("Reset schedule must be in chronological order")
            previous_time = moment
            same_tick = scheduled.setdefault(moment, [])
            if ident in same_tick:
                raise ValueError("Duplicate same-tick reset")
            same_tick.append(ident)
        if manual_action_schedule is None:
            manual_action_schedule = []
        if not isinstance(manual_action_schedule, list) or len(manual_action_schedule) > 1000:
            raise ValueError("At most 1000 explicit manual attempts can be scheduled")
        manual_by_time = {}
        last_manual_time = None
        for row in manual_action_schedule:
            if not isinstance(row, dict) or set(row) != {"time", "id"}:
                raise ValueError("Manual action requires exact time and id fields")
            moment, ident = amount(row["time"]), row["id"]
            if ident not in economy.actions or moment > duration or moment % step != 0:
                raise ValueError("Manual purchase must target a known action on a valid tick")
            if last_manual_time is not None and moment < last_manual_time:
                raise ValueError("Manual attempts must be in chronological order")
            last_manual_time = moment
            manual_by_time.setdefault(moment, []).append(ident)
        state = new_structure_state(
            balances={key: currency.initial for key, currency in economy.currencies.items()},
            action_levels={key: 0 for key in economy.actions})
        events = []
        unlocked = set()
        next_due = {}
        trigger_attempts = {}
        executed = {}
        manual_attempts = {}
        manual_purchases = {}
        hardcaps = {key: currency.cap for key, currency in economy.currencies.items()
                    if currency.cap is not None}
        previously_capped = set()
        previously_softcapped = set()
        nonlinear_fixed_tick_fallbacks = 0

        def emit(time, kind, ident, **details):
            if len(events) >= max_events:
                raise ValueError("Event resource budget exceeded")
            events.append({"time": time, "type": kind, "id": ident, **details})

        def settle_flags(time, state):
            # Only flag-only milestones/layers; dependencies settle in
            # declaration order until no newly reachable flag remains.
            changed = True
            while changed:
                changed = False
                for kind, event_kind in (("milestones", "milestone"),
                                         ("layers", "layer_unlock")):
                    target = state["milestones"] if kind == "milestones" else state["layers"]
                    for ident, item in structure[kind].items():
                        if ident not in target and eligible(state, item["requires"]):
                            if kind == "layers" and any(
                                state["balances"][key] < Decimal(price)
                                for key, price in item["cost"].items()
                            ):
                                continue
                            state = apply_structure_event(structure, state, kind, ident)
                            if kind == "layers" and item["cost"]:
                                emit(time, "layer_purchase", ident)
                            emit(time, event_kind, ident)
                            changed = True
            return state

        tick = 0
        actual_evaluations = 0
        accelerated_jumps = 0
        fixed_ticks_avoided = 0
        while tick <= ticks:
            actual_evaluations += 1
            if actual_evaluations > max_evaluations:
                raise ValueError("Evaluation resource budget exceeded")
            time = step * tick
            state = settle_flags(time, state)
            for ident in scheduled.get(time, []):
                state = apply_structure_event(structure, state, "resets", ident)
                emit(time, "scheduled_reset", ident, count=state["reset_counts"][ident])
                # Explicit reset of a purchased automation also clears any
                # queued automatic trigger for its previous activation.
                for autom_id in list(next_due):
                    if autom_id not in state["active_automations"]:
                        next_due.pop(autom_id)
                # Reset may revoke a gate that was previously true.
                unlocked = {autom_id for autom_id in unlocked
                            if eligible(state, structure["automations"][autom_id]["requires"])}
            if time in scheduled:
                state = settle_flags(time, state)
            # Declared human inputs occur after explicit resets, before
            # automation. Multiple clicks on the same tick retain order.
            for action_id in manual_by_time.get(time, []):
                manual_attempts[action_id] = manual_attempts.get(action_id, 0) + 1
                action = economy.actions[action_id]
                level = state["action_levels"][action_id]
                if action.max_level is not None and level >= action.max_level:
                    emit(time, "manual_action_blocked", action_id, reason="max_level")
                    continue
                prices = cost(action, level)
                if any(state["balances"][key] < value for key, value in prices.items()):
                    emit(time, "manual_action_blocked", action_id, reason="insufficient_currency")
                    continue
                for key, value in prices.items():
                    state["balances"][key] -= value
                state["action_levels"][action_id] += 1
                manual_purchases[action_id] = manual_purchases.get(action_id, 0) + 1
                emit(time, "manual_action_purchase", action_id,
                     level=state["action_levels"][action_id])
                state = settle_flags(time, state)
            for ident, item in structure["automations"].items():
                if not eligible(state, item["requires"]):
                    unlocked.discard(ident)
                elif ident not in unlocked:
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
            capped_now = {key for key, limit in hardcaps.items()
                          if state["balances"][key] >= limit}
            for key in sorted(capped_now - previously_capped):
                emit(time, "hardcap", key)
            previously_capped = capped_now
            if time in checkpoint_set:
                checkpoint_snapshots.append({
                    "time": time, "state": deepcopy(state),
                    "events_so_far": len(events),
                    "trigger_attempts": trigger_attempts.copy(),
                    "executed_actions": executed.copy(),
                })
            # Decimal fractional powers used by softcaps can signal Inexact
            # even for mathematically exact roots. Follow the existing engine
            # rate rounding at model.precision; accounting remains strictly
            # inexact-trapping outside this deliberately scoped calculation.
            with localcontext() as rate_ctx:
                rate_ctx.traps[Inexact] = False
                rates, softcapped = production(
                    economy, state["balances"], state["action_levels"])
            for key in sorted(softcapped - previously_softcapped):
                emit(time, "softcap", key)
            previously_softcapped = softcapped
            if tick == ticks:
                break
            # A supported *hypothetical* milestone multiplier applies after
            # the ordinary economy rate calculation and before production.
            # Cleared milestones stop contributing immediately on reset.
            for ident, milestone in structure["milestones"].items():
                effect = milestone["effect"]
                if ident in state["milestones"] and isinstance(effect, dict):
                    rates[effect["currency"]] *= Decimal(effect["factor"])
            distance = (next_safe_structural_jump(
                state=state, structure=structure, rates=rates, step=step,
                current_time=time, remaining_ticks=ticks - tick,
                reset_times=scheduled, next_due=next_due,
                checkpoint_times=checkpoint_moments,
                manual_times=manual_by_time,
                caps=hardcaps,
                auto_purchase=auto_purchase,
            ) if accelerated and not nonlinear_rates else 1)
            if accelerated and nonlinear_rates:
                nonlinear_fixed_tick_fallbacks += 1
            for key in economy.currencies:
                produced = state["balances"][key] + rates[key] * step * distance
                state["balances"][key] = (min(produced, hardcaps[key])
                                          if key in hardcaps else produced)
            tick += distance
            if distance > 1:
                accelerated_jumps += 1
                fixed_ticks_avoided += distance - 1

        return {
            "duration": duration, "step": step,
            "events": events, "state": state,
            "unlocked_automations": unlocked,
            "trigger_attempts": trigger_attempts,
            "executed_actions": executed,
            "manual_attempts": manual_attempts,
            "manual_purchases": manual_purchases,
            # Automatic actions are observed within this synthetic policy.
            # They are not evidence that a person would have clicked each
            # purchase. Do not infer manual-input savings from this count.
            "automation_manual_actions_replaced": None,
            "automatic_actions_executed_total": sum(executed.values()),
            "manual_replacement_proven": False,
            "tick_evaluations": actual_evaluations,
            "theoretical_fixed_tick_evaluations": ticks + 1,
            "accelerated_jumps": accelerated_jumps,
            "fixed_ticks_avoided": fixed_ticks_avoided,
            "nonlinear_fixed_tick_fallbacks": nonlinear_fixed_tick_fallbacks,
            "scheduled_reset_count": sum(len(rows) for rows in scheduled.values()),
            "reset_counts": state["reset_counts"].copy(),
            "checkpoint_snapshots": checkpoint_snapshots,
            "evaluation_mode": ("hybrid_with_nonlinear_fixed_tick_fallback"
                                if accelerated and nonlinear_rates else
                                "conservative_event_jump_synthetic" if accelerated
                                else "fixed_tick_synthetic"),
            "source_game_parity_verified": False,
            "automatic_balance_ready": False,
        }
