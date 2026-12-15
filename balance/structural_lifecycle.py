"""P2 opt-in structural lifecycle primitives for hypothetical economies.

No automatic source-game conversion, no production tick, and no implicit game rules.
Only the explicitly supported state predicates and transitions may execute.
"""
from copy import deepcopy
from decimal import Decimal, Inexact, ROUND_FLOOR, localcontext

from .model import amount

PREDICATES = {"currency_at_least", "action_level_at_least",
              "milestone_achieved", "reset_count_at_least", "layer_unlocked"}
KINDS = {"automations", "layers", "resets", "milestones"}


def _condition(raw, refs):
    if not isinstance(raw, dict) or raw.get("type") not in PREDICATES:
        raise ValueError("Unsupported condition (AND of known predicates only)")
    typ = raw["type"]
    ident = raw.get("id")
    group = {"currency_at_least": "currencies",
             "action_level_at_least": "actions",
             "milestone_achieved": "milestones",
             "reset_count_at_least": "resets",
             "layer_unlocked": "layers"}[typ]
    if ident not in refs[group]:
        raise ValueError(f"Unknown {group} condition target: {ident}")
    if typ.endswith("at_least"):
        if set(raw) != {"type", "id", "value"}:
            raise ValueError("Threshold predicate requires exact type/id/value")
        threshold = amount(raw["value"])
        if typ != "currency_at_least" and threshold != threshold.to_integral_value():
            raise ValueError("Level and count thresholds must be integers")
    elif set(raw) != {"type", "id"}:
        raise ValueError("Boolean predicate requires exact type/id")
    return deepcopy(raw)


def build_structure(raw, *, currencies, actions):
    """Validate limited new objects; reject unknown effects rather than inventing them."""
    if not isinstance(raw, dict) or set(raw) - KINDS:
        raise ValueError("Unknown structural object category")
    if not isinstance(currencies, (list, tuple, set)) or not isinstance(actions, (list, tuple, set)):
        raise ValueError("Currency/action identifiers must be collections")
    if not currencies or any(not isinstance(x, str) or not x for x in currencies):
        raise ValueError("Invalid currency IDs")
    refs = {"currencies": set(currencies), "actions": set(actions)}
    if refs["currencies"] & refs["actions"]:
        raise ValueError("Currency/action identifiers collide")
    for group in KINDS:
        entries = raw.get(group, {})
        if not isinstance(entries, dict) or any(not isinstance(k, str) or not k for k in entries):
            raise ValueError(f"Invalid {group}")
        refs[group] = set(entries)
    all_ids = set()
    for group in ("currencies", "actions", "automations", "layers", "resets", "milestones"):
        if all_ids & refs[group]:
            raise ValueError("Structural IDs must be unique across kinds")
        all_ids.update(refs[group])
    normalized = {}
    for group in KINDS:
        normalized[group] = {}
        for ident, item in raw.get(group, {}).items():
            if not isinstance(item, dict):
                raise ValueError("Structure entries must be objects")
            allowed = {
                "automations": {"requires", "cost", "operation", "target", "interval", "acquisition", "clock", "phase_ticks", "batch_limit", "spending", "speed_upgrade"},
                "layers": {"requires", "cost"},
                "resets": {"requires", "reset_currencies", "reset_actions",
                           "reward_currency", "reward_amount", "reward_formula", "preserve_if",
                           "preserve_actions_if", "reset_milestones", "reset_layers",
                           "reset_automations", "preserve_milestones_if",
                           "preserve_layers_if", "preserve_automations_if"},
                "milestones": {"requires", "effect"},
            }[group]
            if set(item) - allowed:
                raise ValueError(f"Unsupported {group} rule field: {ident}")
            requires = item.get("requires", [])
            if not isinstance(requires, list):
                raise ValueError("requires must be an AND-list")
            entry = {"requires": [_condition(rule, refs) for rule in requires]}
            if group == "automations":
                if item.get("operation") != "purchase_action" or item.get("target") not in refs["actions"]:
                    raise ValueError("Only explicit purchase_action targets are supported")
                interval = amount(item.get("interval", 0))
                if interval <= 0:
                    raise ValueError("Automation interval must be positive")
                cost = item.get("cost", {})
                acquisition = item.get("acquisition", "paid")
                clock = item.get("clock", "activation_interval")
                phase = item.get("phase_ticks", 0)
                if acquisition not in {"paid", "free_unlock"} or clock not in {"activation_interval", "tick_phase"}:
                    raise ValueError("Unsupported automation acquisition or clock")
                if type(phase) is not int or phase < 0 or (clock == "activation_interval" and phase):
                    raise ValueError("Invalid automation phase")
                if not isinstance(cost, dict) or set(cost) - refs["currencies"] or (acquisition == "paid" and not cost):
                    raise ValueError("Automation needs known currency costs")
                entry.update(operation="purchase_action", target=item["target"],
                             interval=str(interval),
                             cost={k: str(amount(v)) for k, v in cost.items()})
                if acquisition == "paid" and not any(Decimal(x) > 0 for x in entry["cost"].values()):
                    raise ValueError("Automation needs positive purchase cost")
                if acquisition == "free_unlock" and cost:
                    raise ValueError("Free automation must not declare a cost")
                if acquisition != "paid":
                    entry["acquisition"] = acquisition
                if clock != "activation_interval":
                    entry.update(clock=clock, phase_ticks=phase)
                batch = item.get("batch_limit", 1)
                spending = item.get("spending", "sum")
                if type(batch) is not int or not 1 <= batch <= 1000:
                    raise ValueError("Automation batch_limit must be an integer from 1 to 1000")
                if spending not in {"sum", "last", "none"}:
                    raise ValueError("Unsupported automation spending mode")
                if batch != 1:
                    entry["batch_limit"] = batch
                if spending != "sum":
                    entry["spending"] = spending
                speed = item.get("speed_upgrade")
                if speed is not None:
                    if (not isinstance(speed, dict) or
                            set(speed) != {"cost", "ratio", "factor", "min_interval", "max_level"}):
                        raise ValueError("Speed upgrade requires cost/ratio/factor/min_interval/max_level")
                    prices = speed["cost"]
                    if (not isinstance(prices, dict) or not prices or
                            set(prices) - refs["currencies"]):
                        raise ValueError("Speed upgrade needs a declared currency cost")
                    costs = {key: str(amount(value)) for key, value in prices.items()}
                    factor, ratio = amount(speed["factor"]), amount(speed["ratio"])
                    minimum = amount(speed["min_interval"])
                    maximum = speed["max_level"]
                    if (not any(Decimal(value) > 0 for value in costs.values())
                            or ratio < 1 or not 0 < factor < 1 or not 0 < minimum <= interval
                            or type(maximum) is not int or not 1 <= maximum <= 64):
                        raise ValueError("Invalid speed upgrade curve or level limit")
                    entry["speed_upgrade"] = {
                        "cost": costs, "ratio": str(ratio), "factor": str(factor),
                        "min_interval": str(minimum), "max_level": maximum}
            elif group == "layers":
                costs = item.get("cost", {})
                if not isinstance(costs, dict) or set(costs) - refs["currencies"]:
                    raise ValueError("Layer purchase cost references unknown currency")
                parsed_cost = {key: str(amount(value)) for key, value in costs.items()}
                if costs and not any(Decimal(v) > 0 for v in parsed_cost.values()):
                    raise ValueError("Paid layer requires a positive cost")
                entry["cost"] = parsed_cost
            elif group == "resets":
                reset_currency = item.get("reset_currencies", [])
                reset_actions = item.get("reset_actions", [])
                if (not isinstance(reset_currency, list) or not isinstance(reset_actions, list)
                        or set(reset_currency) - refs["currencies"]
                        or set(reset_actions) - refs["actions"]):
                    raise ValueError("Reset targets must be declared")
                reward = item.get("reward_currency")
                if reward not in refs["currencies"] or reward in reset_currency:
                    raise ValueError("Reset reward must survive the reset")
                preserve = item.get("preserve_if", {})
                if (not isinstance(preserve, dict)
                        or set(preserve) - set(reset_currency)
                        or any(not isinstance(v, list) for v in preserve.values())):
                    raise ValueError("Conditional preserve must target reset currencies")
                extra_targets = {
                    "reset_milestones": "milestones",
                    "reset_layers": "layers",
                    "reset_automations": "automations",
                }
                extra_resets = {}
                for field_name, group_name in extra_targets.items():
                    targets = item.get(field_name, [])
                    if (not isinstance(targets, list) or len(targets) != len(set(targets))
                            or set(targets) - refs[group_name]):
                        raise ValueError(f"Invalid {field_name} targets")
                    extra_resets[field_name] = list(targets)
                preserve_targets = {
                    "preserve_actions_if": ("reset_actions", "actions"),
                    "preserve_milestones_if": ("reset_milestones", "milestones"),
                    "preserve_layers_if": ("reset_layers", "layers"),
                    "preserve_automations_if": ("reset_automations", "automations"),
                }
                extra_preserve = {}
                for field_name, (target_field, group_name) in preserve_targets.items():
                    conditions = item.get(field_name, {})
                    targets = (reset_actions if target_field == "reset_actions"
                               else extra_resets[target_field])
                    if (not isinstance(conditions, dict)
                            or set(conditions) - set(targets)
                            or any(not isinstance(values, list)
                                   for values in conditions.values())):
                        raise ValueError(f"Invalid {field_name} conditions")
                    extra_preserve[field_name] = {
                        key: [_condition(x, refs) for x in values]
                        for key, values in conditions.items()
                    }
                formula = item.get("reward_formula")
                if formula is not None:
                    if ("reward_amount" in item or not isinstance(formula, dict)
                            or set(formula) != {"type", "source_currency", "divisor",
                                               "power", "minimum"}
                            or formula["type"] != "floor_scaled_power"):
                        raise ValueError("Reward formula must be explicit and exclusive")
                    source = formula["source_currency"]
                    divisor, minimum = amount(formula["divisor"]), amount(formula["minimum"])
                    power = formula["power"]
                    if (source not in reset_currency or divisor <= 0 or
                            minimum != minimum.to_integral_value() or
                            type(power) is not int or not 1 <= power <= 4):
                        raise ValueError("Invalid reward curve source or parameters")
                    entry["reward_formula"] = {
                        "type": "floor_scaled_power", "source_currency": source,
                        "divisor": str(divisor), "power": power,
                        "minimum": str(minimum)}
                entry.update(reset_currencies=list(reset_currency),
                             reset_actions=list(reset_actions),
                             reward_currency=reward,
                             reward_amount=str(amount(item.get("reward_amount", 0))),
                             preserve_if={k: [_condition(x, refs) for x in v]
                                          for k, v in preserve.items()},
                             **extra_resets, **extra_preserve)
            elif group == "milestones":
                effect = item.get("effect")
                if effect == "flag_only":
                    entry["effect"] = "flag_only"
                elif (isinstance(effect, dict)
                      and set(effect) == {"type", "currency", "factor"}
                      and effect["type"] == "production_multiplier"
                      and effect["currency"] in refs["currencies"]):
                    factor = amount(effect["factor"])
                    if factor <= 0:
                        raise ValueError("Milestone production factor must be positive")
                    entry["effect"] = {
                        "type": "production_multiplier",
                        "currency": effect["currency"],
                        "factor": str(factor),
                    }
                else:
                    raise ValueError("Unsupported milestone effect")
            normalized[group][ident] = entry
    return normalized


def new_structure_state(*, balances, action_levels):
    if not isinstance(balances, dict) or not isinstance(action_levels, dict):
        raise ValueError("State must use mappings")
    return {
        "balances": {key: amount(value) for key, value in balances.items()},
        "action_levels": {key: int(value) if isinstance(value, int) and not isinstance(value, bool)
                          and value >= 0 else _invalid_level()
                          for key, value in action_levels.items()},
        "milestones": set(), "layers": set(), "reset_counts": {},
        "purchased_automations": set(), "active_automations": set(),
    }


def _invalid_level():
    raise ValueError("Action levels must be nonnegative integers")


def eligible(state, requires):
    for rule in requires:
        typ, ident = rule["type"], rule["id"]
        if typ == "currency_at_least":
            ok = state["balances"][ident] >= amount(rule["value"])
        elif typ == "action_level_at_least":
            ok = state["action_levels"][ident] >= int(amount(rule["value"]))
        elif typ == "milestone_achieved":
            ok = ident in state["milestones"]
        elif typ == "layer_unlocked":
            ok = ident in state["layers"]
        elif typ == "reset_count_at_least":
            ok = state["reset_counts"].get(ident, 0) >= int(amount(rule["value"]))
        else:
            raise ValueError("Unsupported predicate")
        if not ok:
            return False
    return True


def apply_structure_event(model, state, kind, ident):
    """Apply an atomic explicit transition; never execute purchased automation.

    The caller owns simulation event ordering and production-rate changes.
    """
    if kind not in {"milestones", "layers", "automations", "resets"} or ident not in model[kind]:
        raise ValueError("Unknown structural event")
    item = model[kind][ident]
    if not eligible(state, item["requires"]):
        raise ValueError("Event is locked")
    updated = deepcopy(state)
    if kind == "milestones":
        if ident in updated["milestones"]:
            raise ValueError("Milestone already achieved")
        updated["milestones"].add(ident)
    elif kind == "layers":
        if ident in updated["layers"]:
            raise ValueError("Layer already unlocked")
        costs = {key: Decimal(value) for key, value in item["cost"].items()}
        if any(updated["balances"][key] < price for key, price in costs.items()):
            raise ValueError("Layer unlock cost cannot be afforded")
        for key, price in costs.items():
            updated["balances"][key] -= price
        updated["layers"].add(ident)
    elif kind == "automations":
        if ident in updated["purchased_automations"]:
            raise ValueError("Automation already purchased")
        costs = {key: Decimal(v) for key, v in item["cost"].items()}
        if any(updated["balances"][key] < value for key, value in costs.items()):
            raise ValueError("Automation cannot be afforded")
        for key, value in costs.items():
            updated["balances"][key] -= value
        updated["purchased_automations"].add(ident)
        # Actual activation must be an explicit separate event.
    else:
        # Evaluate conditional keep against PRE-reset state, not a mutation.
        preserved = {
            key for key, conditions in item["preserve_if"].items()
            if eligible(state, conditions)
        }
        for key in item["reset_currencies"]:
            if key not in preserved:
                updated["balances"][key] = Decimal(0)
        # All keep rules inspect PRE-reset state. The event never
        # silently cascades; each reset's scope must be explicit.
        preserve_by_group = {
            "reset_actions": ("preserve_actions_if", "action_levels"),
            "reset_milestones": ("preserve_milestones_if", "milestones"),
            "reset_layers": ("preserve_layers_if", "layers"),
            "reset_automations": ("preserve_automations_if", "purchased_automations"),
        }
        for reset_field, (preserve_field, state_field) in preserve_by_group.items():
            retained = {
                key for key, conditions in item[preserve_field].items()
                if eligible(state, conditions)
            }
            for key in item[reset_field]:
                if key in retained:
                    continue
                if state_field == "action_levels":
                    updated[state_field][key] = 0
                else:
                    updated[state_field].discard(key)
                if state_field == "purchased_automations":
                    updated["active_automations"].discard(key)
        reward = item["reward_currency"]
        reward_value = Decimal(item["reward_amount"])
        if "reward_formula" in item:
            formula = item["reward_formula"]
            # Read the PRE-reset currency and avoid inexact division traps only
            # while evaluating the explicitly requested floor curve.
            with localcontext() as reward_ctx:
                reward_ctx.traps[Inexact] = False
                scaled = (state["balances"][formula["source_currency"]] /
                          Decimal(formula["divisor"])) ** formula["power"]
                reward_value = max(
                    Decimal(formula["minimum"]),
                    scaled.to_integral_value(rounding=ROUND_FLOOR))
        updated["balances"][reward] += reward_value
        updated["reset_counts"][ident] = updated["reset_counts"].get(ident, 0) + 1
    return updated


def set_automation_active(model, state, ident, enabled):
    if ident not in model["automations"] or not isinstance(enabled, bool):
        raise ValueError("Unknown automation or invalid activation flag")
    if ident not in state["purchased_automations"]:
        raise ValueError("Automation must be purchased before activation")
    updated = deepcopy(state)
    if enabled:
        updated["active_automations"].add(ident)
    else:
        updated["active_automations"].discard(ident)
    return updated
