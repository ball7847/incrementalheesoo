"""Configuration for an original incremental economy."""
from dataclasses import dataclass, field
from decimal import Decimal
import json
from pathlib import Path

ZERO = Decimal(0)
ONE = Decimal(1)


def amount(value):
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, str)):
        raise ValueError("Use a decimal string or JSON number")
    result = Decimal(value)
    if not result.is_finite() or result < 0:
        raise ValueError("Quantities must be finite and nonnegative")
    return result


def amounts(mapping):
    return {key: amount(value) for key, value in mapping.items()}


def integer(value, minimum):
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise ValueError(f"Expected an integer >= {minimum}")
    return value


@dataclass(frozen=True)
class Currency:
    initial: Decimal = ZERO
    rate: Decimal = ZERO
    cap: Decimal | None = None
    softcap_start: Decimal | None = None
    softcap_power: Decimal = ONE
    reset_to: Decimal | None = None


@dataclass(frozen=True)
class Action:
    id: str
    cost: dict
    ratio: Decimal = ONE
    max_level: int | None = None
    production: dict = field(default_factory=dict)
    multiplier: dict = field(default_factory=dict)
    boost_actions: dict = field(default_factory=dict)
    requires: tuple = ()
    scaling_start: int | None = None
    scaling_ratio: Decimal = ONE


@dataclass(frozen=True)
class Milestone:
    id: str
    currency: str | None
    threshold: Decimal | None
    requires: tuple = ()
    action: str | None = None
    action_level: int | None = None


@dataclass(frozen=True)
class Prestige:
    id: str
    currency: str
    threshold: Decimal
    reward: str
    exponent: Decimal
    reset_currencies: tuple
    reset_actions: tuple
    requires: tuple = ()


@dataclass(frozen=True)
class Model:
    currencies: dict
    actions: dict
    milestones: dict
    prestiges: dict
    boost_by_balance: dict
    precision: int


def load_config(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), parse_float=Decimal)


def build_model(raw):
    currencies = {}
    for key, data in raw["currencies"].items():
        currency = Currency(
            initial=amount(data.get("initial", 0)),
            rate=amount(data.get("rate", 0)),
            cap=amount(data["cap"]) if "cap" in data else None,
            softcap_start=amount(data["softcap_start"]) if "softcap_start" in data else None,
            softcap_power=amount(data.get("softcap_power", 1)),
            reset_to=amount(data["reset_to"]) if "reset_to" in data else None,
        )
        if currency.cap is not None and currency.initial > currency.cap:
            raise ValueError(f"Initial balance exceeds hardcap: {key}")
        if currency.cap is not None and currency.reset_to is not None and currency.reset_to > currency.cap:
            raise ValueError(f"Reset balance exceeds hardcap: {key}")
        if currency.softcap_start == ZERO or not ZERO < currency.softcap_power <= ONE:
            raise ValueError(f"Invalid production softcap: {key}")
        currencies[key] = currency
    actions = {}
    for key, data in raw.get("actions", {}).items():
        action = Action(
            id=key,
            cost=amounts(data["cost"]),
            ratio=amount(data.get("ratio", 1)),
            max_level=integer(data["max_level"], 1) if "max_level" in data else None,
            production=amounts(data.get("production", {})),
            multiplier=amounts(data.get("multiplier", {})),
            boost_actions=amounts(data.get("boost_actions", {})),
            requires=tuple(data.get("requires", ())),
            scaling_start=integer(data["scaling_start"], 0) if "scaling_start" in data else None,
            scaling_ratio=amount(data.get("scaling_ratio", 1)),
        )
        if not any(action.cost.values()) or action.ratio < ONE or action.scaling_ratio < ONE:
            raise ValueError(f"Expected a positive cost and ratios >= 1: {key}")
        if any(value < ONE for value in action.multiplier.values()):
            raise ValueError(f"Upgrade multipliers must be >= 1: {key}")
        if any(value < ONE for value in action.boost_actions.values()):
            raise ValueError(f"Targeted producer multipliers must be >= 1: {key}")
        actions[key] = action
    milestones = {}
    for key, data in raw.get("milestones", {}).items():
        has_currency = "currency" in data or "threshold" in data
        has_action = "action" in data or "action_level" in data
        if has_currency == has_action:
            raise ValueError(f"Milestone must use exactly one state condition: {key}")
        if has_currency:
            if not ("currency" in data and "threshold" in data):
                raise ValueError(f"Milestone currency and threshold must both exist: {key}")
            milestone = Milestone(
                key, data["currency"], amount(data["threshold"]),
                tuple(data.get("requires", ())))
        else:
            if not ("action" in data and "action_level" in data):
                raise ValueError(f"Milestone action and action_level must both exist: {key}")
            milestone = Milestone(
                key, None, None, tuple(data.get("requires", ())),
                data["action"], integer(data["action_level"], 1))
        milestones[key] = milestone
    prestiges = {}
    for key, data in raw.get("prestiges", {}).items():
        p = Prestige(
            key, data["currency"], amount(data["threshold"]), data["reward"],
            amount(data["exponent"]), tuple(data["reset_currencies"]),
            tuple(data.get("reset_actions", ())), tuple(data.get("requires", ())),
        )
        if (not p.exponent or not p.threshold or p.currency == p.reward
                or p.currency not in p.reset_currencies or p.reward in p.reset_currencies):
            raise ValueError(f"Prestige must reset its input and retain its reward: {key}")
        prestiges[key] = p
    boost = {
        source: amounts(values) for source, values in raw.get("boost_by_balance", {}).items()
    }
    model = Model(currencies, actions, milestones, prestiges, boost,
                  integer(raw.get("precision", 48), 16))
    validate_references(model)
    return model


def validate_references(model):
    if not model.currencies:
        raise ValueError("At least one currency is required")
    currency_ids = model.currencies.keys()
    action_ids = model.actions.keys()
    milestone_ids = model.milestones.keys()
    prestige_ids = model.prestiges.keys()
    known = set()
    for ids in (currency_ids, action_ids, milestone_ids, prestige_ids):
        if known.intersection(ids):
            raise ValueError("Currency, action, milestone and prestige IDs must be distinct")
        known.update(ids)
    for action in model.actions.values():
        if (set(action.cost) | set(action.production) | set(action.multiplier)) - currency_ids:
            raise ValueError(f"Unknown action currency: {action.id}")
        for producer in action.boost_actions:
            if producer not in action_ids:
                raise ValueError(f"Targeted producer action does not exist: {action.id} -> {producer}")
            if not model.actions[producer].production:
                raise ValueError(f"Targeted action has no additive production: {action.id} -> {producer}")
    for milestone in model.milestones.values():
        if milestone.action is not None:
            if milestone.action not in action_ids:
                raise ValueError(f"Unknown milestone action: {milestone.id}")
            action = model.actions[milestone.action]
            if action.max_level is not None and milestone.action_level > action.max_level:
                raise ValueError(f"Milestone unreachable action level: {milestone.id}")
        elif milestone.currency not in currency_ids:
            raise ValueError(f"Unknown milestone currency: {milestone.id}")
    for prestige in model.prestiges.values():
        if ({prestige.reward} | set(prestige.reset_currencies)) - currency_ids:
            raise ValueError(f"Unknown prestige currency: {prestige.id}")
        if set(prestige.reset_actions) - action_ids:
            raise ValueError(f"Unknown reset action: {prestige.id}")
        currency = model.currencies[prestige.currency]
        reset_balance = currency.reset_to if currency.reset_to is not None else currency.initial
        if reset_balance >= prestige.threshold:
            raise ValueError(f"Prestige would remain ready immediately after reset: {prestige.id}")
    for source, targets in model.boost_by_balance.items():
        if source not in currency_ids or targets.keys() - currency_ids:
            raise ValueError(f"Unknown boost currency: {source}")
    for mechanic in (*model.actions.values(), *model.milestones.values(), *model.prestiges.values()):
        if set(mechanic.requires) - milestone_ids:
            raise ValueError(f"Unknown milestone prerequisite: {mechanic.id}")

    pending = dict(model.milestones)
    reachable = set()
    while pending:
        ready = {key for key, value in pending.items() if set(value.requires) <= reachable}
        if not ready:
            raise ValueError(f"Milestone dependency cycle: {', '.join(sorted(pending))}")
        reachable.update(ready)
        pending = {key: value for key, value in pending.items() if key not in ready}
