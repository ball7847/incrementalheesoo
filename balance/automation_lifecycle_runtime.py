"""Opt-in fixed-tick runtime for hypothetical purchase-action automation.

Lifecycle events are separate: unlock, purchase, activation, execution.
Not a simulation of any specific original game's automatic purchasing semantics.
"""
from copy import deepcopy
from decimal import Decimal, Inexact, ROUND_CEILING, localcontext

from .engine import cost, production
from .currency_ledger_conservation import reconcile_currency_ledger
from .credited_rate_recovery import (
    begin_credited_recovery, observe_credited_recovery, end_credited_recovery,
    credited_interval_rate)
from .reset_transition_audit import audit_reset_state_transition
from .automation_stage_observations import collect_automation_stages
from .reset_action_recovery import summarize_action_recovery
from .reset_production_rate_recovery import (
    effective_production_rates, begin_rate_recovery,
    observe_rate_recovery, end_rate_recovery,
)
from .model import amount, integer
from .structural_event_jump import next_safe_structural_jump
from .structural_lifecycle import (
    apply_structure_event, eligible, new_structure_state, set_automation_active,
)


MAX_ACCELERATED_HORIZON_TICKS = 100_000_000


def run_automation_lifecycle(economy, structure, duration, step, *,
                             auto_purchase=True, auto_activate=True,
                             reset_schedule=None,
                             max_ticks=100000, max_events=100000,
                             accelerated=False, max_evaluations=None,
                             checkpoint_times=None,
                             manual_action_schedule=None,
                             automatic_reset_policy=None,
                             speed_upgrade_schedule=None):
    """Return complete synthetic fixed-step automation events and final state.

    Tick order: milestone/layer closure, explicitly scheduled resets,
    milestone/layer re-evaluation, declared condition-driven resets in policy
    order, manual inputs, automation unlock/purchase/activation, due automatic
    action, then production. No reset is inferred without a declared policy.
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
        if structure["resets"] and automatic_reset_policy is None:
            raise ValueError("Reset definitions require an explicit reset schedule or automatic policy")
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
        # Theoretical skipped ticks differ from actual evaluation count.
        # Refuse unbounded horizons even when event jumps are enabled.
        if accelerated:
            if ticks > MAX_ACCELERATED_HORIZON_TICKS:
                raise ValueError("Accelerated game-clock horizon budget exceeded")
        elif ticks > max_ticks:
            raise ValueError("Fixed-tick resource budget exceeded")
        if automatic_reset_policy is None:
            automatic_reset_policy = []
        if not isinstance(automatic_reset_policy, list) or len(automatic_reset_policy) > 32:
            raise ValueError("At most 32 explicit automatic reset rules")
        auto_reset_rules = []
        auto_reset_ids = set()
        for rule in automatic_reset_policy:
            if (not isinstance(rule, dict)
                    or set(rule) != {"id", "earliest_time", "min_interval", "max_executions"}):
                raise ValueError("Automatic reset requires exact id/earliest_time/min_interval/max_executions")
            ident = rule["id"]
            if (not isinstance(ident, str) or ident not in structure["resets"]
                    or ident in auto_reset_ids):
                raise ValueError("Unknown or duplicate automatic reset")
            earliest, interval = amount(rule["earliest_time"]), amount(rule["min_interval"])
            maximum = integer(rule["max_executions"], 1)
            if not interval or earliest % step or interval % step or maximum > 10000:
                raise ValueError("Automatic reset interval must be positive, aligned and bounded")
            auto_reset_ids.add(ident)
            auto_reset_rules.append((ident, earliest, interval, maximum))
        for item in structure["automations"].values():
            interval = amount(item["interval"])
            if interval % step != 0:
                raise ValueError("Automation intervals must align to fixed tick")
            if item.get("clock") == "tick_phase" and item.get("phase_ticks", 0) >= interval // step:
                raise ValueError("Automation phase must be smaller than period ticks")
        if speed_upgrade_schedule is None:
            speed_upgrade_schedule = []
        if not isinstance(speed_upgrade_schedule, list) or len(speed_upgrade_schedule) > 1000:
            raise ValueError("At most 1000 declared speed purchases")
        speed_by_time = {}
        last_speed_time = None
        for row in speed_upgrade_schedule:
            if not isinstance(row, dict) or set(row) != {"time", "id"}:
                raise ValueError("Speed purchase requires exact time and id")
            time, ident = amount(row["time"]), row["id"]
            if (ident not in structure["automations"] or
                    "speed_upgrade" not in structure["automations"][ident] or
                    time > duration or time % step or
                    (last_speed_time is not None and time < last_speed_time)):
                raise ValueError("Unknown, off-tick or unordered speed upgrade")
            last_speed_time = time
            speed_by_time.setdefault(time, []).append(ident)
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
        purchased_levels = {}
        speed_levels = {ident: 0 for ident in structure["automations"]}
        speed_attempts = {}
        speed_purchases = {}
        manual_attempts = {}
        manual_purchases = {}
        # Independent, nonnegative gross flow accounting. Reset wipes are
        # not purchases; capped-away production is not credited.
        reset_transition_audits = []
        reset_rate_recovery_windows = []
        reset_credited_recovery_windows = []
        last_credited_rates = {}
        currency_ledger = {
            key: {"produced": Decimal(0), "spent_manual": Decimal(0),
                  "spent_automatic": Decimal(0), "spent_layer": Decimal(0),
                  "spent_automation": Decimal(0), "spent_speed": Decimal(0),
                  "reset_reward": Decimal(0), "reset_wiped": Decimal(0)}
            for key in economy.currencies
        }
        auto_reset_counts = {}
        last_reset_time = {}
        late_state_recheck_ticks = 0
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
                            if kind == "layers":
                                for key, price in item["cost"].items():
                                    currency_ledger[key]["spent_layer"] += Decimal(price)
                            if kind == "layers" and item["cost"]:
                                emit(time, "layer_purchase", ident)
                            emit(time, event_kind, ident)
                            changed = True
            return state

        def perform_reset(time, state, ident, kind, unlocked):
            before_state = state
            if reset_rate_recovery_windows and (
                    reset_rate_recovery_windows[-1]["observation_end_reason"] is None):
                end_rate_recovery(reset_rate_recovery_windows[-1], time, "next_reset")
            if reset_credited_recovery_windows and (
                    reset_credited_recovery_windows[-1]["observation_end_reason"] is None):
                end_credited_recovery(reset_credited_recovery_windows[-1], time, "next_reset")
            before = state["balances"].copy()
            state = apply_structure_event(structure, state, "resets", ident)
            reset_transition_audits.append(audit_reset_state_transition(
                structure, before_state, state, ident, time=time, kind=kind))
            reset_rate_recovery_windows.append(begin_rate_recovery(
                economy, structure, before_state, time, ident,
                state["reset_counts"][ident], kind))
            reset_credited_recovery_windows.append(begin_credited_recovery(
                time, ident, state["reset_counts"][ident], kind,
                last_credited_rates, economy.currencies))
            reward = structure["resets"][ident]["reward_currency"]
            for key in economy.currencies:
                if key == reward:
                    currency_ledger[key]["reset_reward"] += state["balances"][key] - before[key]
                elif before[key] > state["balances"][key]:
                    currency_ledger[key]["reset_wiped"] += before[key] - state["balances"][key]
            emit(time, kind, ident, count=state["reset_counts"][ident])
            last_reset_time[ident] = time
            # Preserve due clocks only for automations whose active state
            # survives the explicit pre-state-dependent reset.
            for autom_id in list(next_due):
                if autom_id not in state["active_automations"]:
                    next_due.pop(autom_id)
            for autom_id in speed_levels:
                if autom_id not in state["purchased_automations"]:
                    speed_levels[autom_id] = 0
            unlocked = {autom_id for autom_id in unlocked
                        if eligible(state, structure["automations"][autom_id]["requires"])}
            return state, unlocked

        def speed_interval(item, level):
            upgrade = item.get("speed_upgrade")
            if not upgrade or not level:
                return Decimal(item["interval"])
            # Avoid Decimal precision traps in power/rounding only; the
            # actual currency debit remains precise and inexact-trapping.
            with localcontext() as factor_ctx:
                factor_ctx.traps[Inexact] = False
                raw = max(Decimal(upgrade["min_interval"]),
                          Decimal(item["interval"]) * Decimal(upgrade["factor"]) ** level)
                tick_count = int((raw / step).to_integral_value(rounding=ROUND_CEILING))
            return step * max(1, tick_count)

        def due_after_activation(time, tick, item, level):
            interval = speed_interval(item, level)
            if item.get("clock") == "tick_phase":
                period = int(interval // step)
                return time + step * ((item["phase_ticks"] - tick) % period)
            return time + interval

        def reset_due(ident, earliest, interval):
            return max(earliest, last_reset_time[ident] + interval
                       if ident in last_reset_time else earliest)

        tick = 0
        actual_evaluations = 0
        accelerated_jumps = 0
        fixed_ticks_avoided = 0
        while tick <= ticks:
            actual_evaluations += 1
            if actual_evaluations > max_evaluations:
                raise ValueError("Evaluation resource budget exceeded")
            time = step * tick
            late_mutation = False
            state = settle_flags(time, state)
            for ident in scheduled.get(time, []):
                state, unlocked = perform_reset(time, state, ident, "scheduled_reset", unlocked)
            if time in scheduled:
                state = settle_flags(time, state)
            # Declared rules are examined once, in list order, with the
            # updated state after each preceding reset. A positive cooldown
            # and per-rule execution cap prevent zero-time reset loops.
            for ident, earliest, interval, maximum in auto_reset_rules:
                if (auto_reset_counts.get(ident, 0) >= maximum
                        or time < reset_due(ident, earliest, interval)
                        or not eligible(state, structure["resets"][ident]["requires"])):
                    continue
                state, unlocked = perform_reset(time, state, ident, "automatic_reset", unlocked)
                auto_reset_counts[ident] = auto_reset_counts.get(ident, 0) + 1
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
                    currency_ledger[key]["spent_manual"] += value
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
            if auto_purchase or any(x.get("acquisition") == "free_unlock" for x in structure["automations"].values()):
                for ident, item in structure["automations"].items():
                    free = item.get("acquisition") == "free_unlock"
                    if not free and not auto_purchase:
                        continue
                    if ident not in unlocked or ident in state["purchased_automations"]:
                        continue
                    if all(state["balances"][key] >= Decimal(value)
                           for key, value in item["cost"].items()):
                        state = apply_structure_event(structure, state, "automations", ident)
                        for key, price in item["cost"].items():
                            currency_ledger[key]["spent_automation"] += Decimal(price)
                        emit(time, "automation_granted" if free else "automation_purchase", ident)
                        late_mutation = True
            if auto_activate:
                for ident in structure["automations"]:
                    if ident in state["purchased_automations"] and ident not in state["active_automations"]:
                        state = set_automation_active(structure, state, ident, True)
                        item = structure["automations"][ident]
                        next_due[ident] = due_after_activation(
                            time, tick, item, speed_levels[ident])
                        emit(time, "automation_activation", ident)
            for ident in speed_by_time.get(time, []):
                speed_attempts[ident] = speed_attempts.get(ident, 0) + 1
                item = structure["automations"][ident]
                upgrade = item["speed_upgrade"]
                level = speed_levels[ident]
                reason = None
                if ident not in state["purchased_automations"]:
                    reason = "not_owned"
                elif level >= upgrade["max_level"]:
                    reason = "max_level"
                else:
                    with localcontext() as cost_ctx:
                        cost_ctx.traps[Inexact] = False
                        prices = {key: Decimal(value) * Decimal(upgrade["ratio"]) ** level
                                  for key, value in upgrade["cost"].items()}
                    if any(state["balances"][key] < price for key, price in prices.items()):
                        reason = "insufficient_currency"
                if reason:
                    emit(time, "automation_speed_blocked", ident, reason=reason)
                    continue
                for key, price in prices.items():
                    state["balances"][key] -= price
                    currency_ledger[key]["spent_speed"] += price
                speed_levels[ident] += 1
                speed_purchases[ident] = speed_purchases.get(ident, 0) + 1
                effective = speed_interval(item, speed_levels[ident])
                if ident in state["active_automations"]:
                    next_due[ident] = due_after_activation(time, tick, item, speed_levels[ident])
                emit(time, "automation_speed_upgrade", ident,
                     level=speed_levels[ident], interval=effective)
                late_mutation = True
            for ident, item in structure["automations"].items():
                if ident not in state["active_automations"] or time < next_due[ident]:
                    continue
                next_due[ident] += speed_interval(item, speed_levels[ident])
                trigger_attempts[ident] = trigger_attempts.get(ident, 0) + 1
                action_id = item["target"]
                action = economy.actions[action_id]
                level = state["action_levels"][action_id]
                if action.max_level is not None and level >= action.max_level:
                    continue
                # Bounded purchase batch, evaluated against the declared
                # spending rule. No implicit source-game bulk inverse.
                batch = item.get("batch_limit", 1)
                spending = item.get("spending", "sum")
                bought = 0
                debit = {}
                for offset in range(batch):
                    candidate_level = level + offset
                    if action.max_level is not None and candidate_level >= action.max_level:
                        break
                    prices = cost(action, candidate_level)
                    if spending == "sum":
                        proposed = {key: debit.get(key, Decimal(0)) + value
                                    for key, value in prices.items()}
                    else:
                        proposed = prices
                    if any(state["balances"][key] < value for key, value in proposed.items()):
                        break
                    bought += 1
                    debit = proposed
                if not bought:
                    continue
                if spending != "none":
                    for key, value in debit.items():
                        state["balances"][key] -= value
                        currency_ledger[key]["spent_automatic"] += value
                state["action_levels"][action_id] += bought
                executed[ident] = executed.get(ident, 0) + 1
                purchased_levels[ident] = purchased_levels.get(ident, 0) + bought
                details = {"levels_bought": bought, "spending": spending} if batch != 1 or spending != "sum" else {}
                emit(time, "automatic_action", ident, target=action_id,
                     level=state["action_levels"][action_id], **details)
                late_mutation = True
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
            # The SAME effective rate calculation is used for actual production
            # and reset recovery. It includes post-softcap milestone factors.
            rates, softcapped = effective_production_rates(economy, structure, state)
            for key in sorted(softcapped - previously_softcapped):
                emit(time, "softcap", key)
            previously_softcapped = softcapped
            if reset_rate_recovery_windows and (
                    reset_rate_recovery_windows[-1]["observation_end_reason"] is None):
                observe_rate_recovery(reset_rate_recovery_windows[-1], time, rates)
            if tick == ticks:
                break
            # Rates already include currently owned milestone modifiers.
            # Cooldown expiration is an explicit boundary. If a rule
            # becomes eligible only after its evaluation phase (a preceding
            # automatic reset, manual purchase or other late action), revisit
            # the next tick rather than leap over the first opportunity.
            reset_boundaries = set(scheduled)
            for ident, earliest, interval, maximum in auto_reset_rules:
                if auto_reset_counts.get(ident, 0) >= maximum:
                    continue
                due = reset_due(ident, earliest, interval)
                if due > time:
                    reset_boundaries.add(due)
                elif eligible(state, structure["resets"][ident]["requires"]):
                    reset_boundaries.add(time + step)
            distance = (next_safe_structural_jump(
                state=state, structure=structure, rates=rates, step=step,
                current_time=time, remaining_ticks=ticks - tick,
                reset_times=reset_boundaries, next_due=next_due,
                checkpoint_times=checkpoint_moments,
                manual_times={**manual_by_time, **speed_by_time},
                caps=hardcaps,
                auto_purchase=auto_purchase,
            ) if accelerated and not nonlinear_rates and not late_mutation else 1)
            # Late purchases can satisfy next-tick flag/reset predicates or
            # revoke an automation gate. Preserve the fixed-tick phase order.
            if accelerated and late_mutation:
                late_state_recheck_ticks += 1
            if accelerated and nonlinear_rates:
                nonlinear_fixed_tick_fallbacks += 1
            credited_in_interval = {}
            for key in economy.currencies:
                before_production = state["balances"][key]
                produced = before_production + rates[key] * step * distance
                state["balances"][key] = (min(produced, hardcaps[key])
                                          if key in hardcaps else produced)
                accepted = state["balances"][key] - before_production
                currency_ledger[key]["produced"] += accepted
                credited_in_interval[key] = accepted
            interval_seconds = step * distance
            last_credited_rates.update({
                key: credited_interval_rate(accepted, interval_seconds)
                for key, accepted in credited_in_interval.items()})
            if reset_credited_recovery_windows and (
                    reset_credited_recovery_windows[-1]["observation_end_reason"] is None):
                observe_credited_recovery(
                    reset_credited_recovery_windows[-1], time,
                    time + interval_seconds, credited_in_interval)
            tick += distance
            if distance > 1:
                accelerated_jumps += 1
                fixed_ticks_avoided += distance - 1

        if reset_rate_recovery_windows and (
                reset_rate_recovery_windows[-1]["observation_end_reason"] is None):
            end_rate_recovery(reset_rate_recovery_windows[-1], duration, "simulation_horizon")
        if reset_credited_recovery_windows and (
                reset_credited_recovery_windows[-1]["observation_end_reason"] is None):
            end_credited_recovery(reset_credited_recovery_windows[-1],
                                  duration, "simulation_horizon")
        stages = collect_automation_stages(structure, events, duration)
        action_recovery = summarize_action_recovery(reset_transition_audits, events, duration)
        conservation = reconcile_currency_ledger(
            {key: currency.initial for key, currency in economy.currencies.items()},
            state["balances"], currency_ledger)
        return {
            "duration": duration, "step": step,
            "events": events, "state": state,
            "unlocked_automations": unlocked,
            "trigger_attempts": trigger_attempts,
            "executed_actions": executed,
            "automatic_purchased_levels": purchased_levels,
            "automation_speed_levels": speed_levels.copy(),
            "automation_speed_attempts": speed_attempts.copy(),
            "automation_speed_purchases": speed_purchases.copy(),
            "manual_attempts": manual_attempts,
            "manual_purchases": manual_purchases,
            "currency_ledger": currency_ledger,
            "currency_conservation": conservation,
            "reset_transition_audits": reset_transition_audits,
            "automation_lifecycle_stages": stages,
            "post_reset_action_recovery": action_recovery,
            "post_reset_production_rate_recovery": reset_rate_recovery_windows,
            "post_reset_credited_rate_recovery": reset_credited_recovery_windows,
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
            "automatic_reset_counts": auto_reset_counts.copy(),
            "automatic_reset_count": sum(auto_reset_counts.values()),
            "late_state_recheck_ticks": late_state_recheck_ticks,
            "reset_counts": state["reset_counts"].copy(),
            "checkpoint_snapshots": checkpoint_snapshots,
            "evaluation_mode": ("hybrid_with_nonlinear_fixed_tick_fallback"
                                if accelerated and nonlinear_rates else
                                "conservative_event_jump_synthetic" if accelerated
                                else "fixed_tick_synthetic"),
            "source_game_parity_verified": False,
            "automatic_balance_ready": False,
        }
