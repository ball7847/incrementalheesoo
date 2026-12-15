"""Deterministic fixed-step simulation with Decimal accounting."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR, localcontext
from typing import Literal

from .model import Model, ONE, ZERO, amount, integer


@dataclass(frozen=True)
class Policy:
    priority: tuple
    mode: Literal["idle", "manual", "priority"] = "priority"
    activate_at: Decimal | str | int = ZERO
    requires: str | None = None
    manual_interval: Decimal | str | int = ONE
    max_per_step: int = 100
    action_earliest_at: dict | None = None


def cost(action, level):
    scaling = max(0, level - action.scaling_start) if action.scaling_start is not None else 0
    factor = action.ratio ** level * action.scaling_ratio ** scaling
    return {key: value * factor for key, value in action.cost.items()}


def production(model, balances, levels):
    rates = {key: currency.rate for key, currency in model.currencies.items()}
    # Aggregate sparse, level-dependent producer boosts before global effects.
    targeted = {}
    for key, action in model.actions.items():
        if not levels[key]:
            continue
        for producer, factor in action.boost_actions.items():
            targeted[producer] = targeted.get(producer, ONE) * factor ** levels[key]
    for key, action in model.actions.items():
        level = levels[key]
        if not level:
            continue
        boosted = targeted.get(key, ONE)
        for currency, per_level in action.production.items():
            rates[currency] += per_level * level * boosted
    for key, action in model.actions.items():
        for currency, multiplier in action.multiplier.items():
            rates[currency] *= multiplier ** levels[key]
    for source, targets in model.boost_by_balance.items():
        for target, boost in targets.items():
            rates[target] *= ONE + balances[source] * boost
    softcapped = set()
    for key, currency in model.currencies.items():
        start = currency.softcap_start
        if start is not None and rates[key] > start and currency.softcap_power != ONE:
            rates[key] = start * (rates[key] / start) ** currency.softcap_power
            softcapped.add(key)
    return rates, softcapped


def grant(balance, delta, currency):
    result = balance + delta
    return min(result, currency.cap) if currency.cap is not None else result


class Simulation:
    def __init__(self, model, policy, prestige_gate_mode):
        self.model = model
        self.policy = policy
        self.prestige_gate_mode = prestige_gate_mode
        self.balances = {key: currency.initial for key, currency in model.currencies.items()}
        self.prestige_gate_balance = self.balances.copy()
        self.levels = dict.fromkeys(model.actions, 0)
        self.achieved = {}
        self.events = []
        self.softcapped = set()
        self.capped = set()
        self.diagnostics = []
        self.next_manual = amount(policy.activate_at)

    def milestones(self, time):
        while True:
            newly_achieved = []
            for key, item in self.model.milestones.items():
                if (key not in self.achieved
                        and (self.levels[item.action] >= item.action_level
                             if item.action is not None
                             else self.balances[item.currency] >= item.threshold)
                        and self.achieved.keys() >= set(item.requires)):
                    self.achieved[key] = time
                    newly_achieved.append(key)
                    self.events.append({"time": time, "type": "milestone", "id": key})
            if not newly_achieved:
                return

    def attempt(self, key, time):
        starts = self.policy.action_earliest_at or {}
        if key in starts and time < amount(starts[key]):
            return False
        if key in self.model.actions:
            action = self.model.actions[key]
            level = self.levels[key]
            if action.max_level is not None and level >= action.max_level:
                return False
            if not self.achieved.keys() >= set(action.requires):
                return False
            prices = cost(action, level)
            if any(self.balances[currency] < price for currency, price in prices.items()):
                return False
            for currency, price in prices.items():
                self.balances[currency] -= price
            self.levels[key] += 1
            self.events.append({"time": time, "type": "purchase", "id": key, "level": level + 1})
            return True

        prestige = self.model.prestiges[key]
        current = self.balances[prestige.currency]
        gate_balance = (self.prestige_gate_balance[prestige.currency]
                        if self.prestige_gate_mode == "source_preproduction_cache" else current)
        if gate_balance < prestige.threshold or not self.achieved.keys() >= set(prestige.requires):
            return False
        reward = ((current / prestige.threshold) ** prestige.exponent).to_integral_value(
            rounding=ROUND_FLOOR
        )
        for currency in prestige.reset_currencies:
            item = self.model.currencies[currency]
            self.balances[currency] = item.reset_to if item.reset_to is not None else item.initial
            # An actual reset invalidates the old eligibility cache immediately.
            # Otherwise an already-ready source cache could repeat resets in the same tick.
            self.prestige_gate_balance[currency] = self.balances[currency]
        for action in prestige.reset_actions:
            self.levels[action] = 0
        self.balances[prestige.reward] = grant(
            self.balances[prestige.reward], reward, self.model.currencies[prestige.reward]
        )
        self.events.append({"time": time, "type": "prestige", "id": key, "reward": reward})
        return True

    def transact(self, time):
        policy = self.policy
        if (policy.mode == "idle" or time < amount(policy.activate_at)
                or (policy.requires is not None and policy.requires not in self.achieved)):
            return
        if policy.mode == "manual":
            if time < self.next_manual:
                return
            self.next_manual = time + amount(policy.manual_interval)
        seen = set()
        for _ in range(1 if policy.mode == "manual" else policy.max_per_step):
            signature = (tuple(self.balances.values()), tuple(self.levels.values()), tuple(self.achieved))
            if signature in seen:
                self.diagnostics.append({"type": "same_tick_cycle", "time": time})
                return
            seen.add(signature)
            if not any(self.attempt(key, time) for key in policy.priority):
                return
            self.milestones(time)
        if policy.mode == "priority":
            self.diagnostics.append({"type": "transaction_budget", "time": time})


def run(model: Model, policy: Policy, duration, step, *, record_samples=True,
        prestige_gate_mode="current_balance"):
    duration, step = amount(duration), amount(step)
    if not step or duration > step * 1_000_000:
        raise ValueError("Use a positive step and at most 1000000 ticks")
    if prestige_gate_mode not in {"current_balance", "source_preproduction_cache"}:
        raise ValueError("Unknown Prestige gate mode")
    starts = policy.action_earliest_at or {}
    if not isinstance(starts, dict):
        raise ValueError("Action start times must be an object")
    if set(starts) - model.actions.keys():
        raise ValueError("Only registered purchases can have action_earliest_at")
    for key, timestamp in starts.items():
        begin = amount(timestamp)
        if begin < ZERO or begin > duration:
            raise ValueError("Purchase earliest-at must fall within simulation duration")
    if set(policy.priority) - (model.actions.keys() | model.prestiges.keys()):
        raise ValueError("Unknown policy priority")
    if policy.requires is not None and policy.requires not in model.milestones:
        raise ValueError("Unknown policy activation milestone")
    if policy.mode not in {"idle", "manual", "priority"}:
        raise ValueError("Unknown policy mode")
    if not amount(policy.manual_interval):
        raise ValueError("Manual interval must be positive")
    integer(policy.max_per_step, 1)
    with localcontext() as context:
        context.prec = model.precision
        state = Simulation(model, policy, prestige_gate_mode)
        time = ZERO
        samples = []
        while True:
            state.milestones(time)
            state.transact(time)
            if prestige_gate_mode == "source_preproduction_cache":
                # Mimic preproduction updateTemp cache: eligibility at this time
                # used the previous snapshot; this tick refreshes it for next time.
                state.prestige_gate_balance = state.balances.copy()
            rates, softcapped = production(model, state.balances, state.levels)
            for key in sorted(softcapped - state.softcapped):
                state.events.append({"time": time, "type": "softcap", "id": key})
            state.softcapped = softcapped
            capped = {key for key, currency in model.currencies.items()
                      if currency.cap is not None and state.balances[key] >= currency.cap}
            for key in sorted(capped - state.capped):
                state.events.append({"time": time, "type": "hardcap", "id": key})
            state.capped = capped
            if record_samples or time == duration:
                samples.append({"time": time, "balances": state.balances.copy(), "rates": rates})
            if time == duration:
                break
            tick = min(step, duration - time)
            for key, currency in model.currencies.items():
                state.balances[key] = grant(state.balances[key], rates[key] * tick, currency)
            time += tick
        for key, milestone in model.milestones.items():
            if key in state.achieved:
                continue
            currency = model.currencies[milestone.currency] if milestone.currency is not None else None
            issue = ("cap_below_threshold" if currency is not None
                     and currency.cap is not None and currency.cap < milestone.threshold
                     else "target_not_reached")
            state.diagnostics.append({"id": key, "type": issue})
        if not any(rates.values()) and not any(state.achieved):
            state.diagnostics.append({"type": "zero_final_production"})
        return {
            "duration": duration, "step": step, "mode": policy.mode,
            "prestige_gate_mode": prestige_gate_mode,
            "priority": list(policy.priority), "activate_at": amount(policy.activate_at),
            "activation_milestone": policy.requires, "manual_interval": amount(policy.manual_interval),
            "max_per_step": policy.max_per_step, "precision": model.precision,
            "action_earliest_at": {key: amount(time) for key, time in (policy.action_earliest_at or {}).items()},
            "milestones": state.achieved, "levels": state.levels,
            "events": state.events, "samples": samples, "diagnostics": state.diagnostics,
        }
