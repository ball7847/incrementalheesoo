"""P2 opt-in structural lifecycle primitives for hypothetical economies.

No automatic source-game conversion, no production tick, and no implicit game rules.
Only the explicitly supported state predicates and transitions may execute.
"""
from copy import deepcopy
from decimal import Decimal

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
                "automations": {"requires", "cost", "operation", "target", "interval"},
                "layers": {"requires"},
                "resets": {"requires", "reset_currencies", "reset_actions",
                           "reward_currency", "reward_amount", "preserve_if"},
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
                if not isinstance(cost, dict) or not cost or set(cost) - refs["currencies"]:
                    raise ValueError("Automation needs known currency costs")
                entry.update(operation="purchase_action", target=item["target"],
                             interval=str(interval),
                             cost={k: str(amount(v)) for k, v in cost.items()})
                if not any(Decimal(x) > 0 for x in entry["cost"].values()):
                    raise ValueError("Automation needs positive purchase cost")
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
                entry.update(reset_currencies=list(reset_currency),
                             reset_actions=list(reset_actions),
                             reward_currency=reward,
                             reward_amount=str(amount(item.get("reward_amount", 0))),
                             preserve_if={k: [_condition(x, refs) for x in v]
                                          for k, v in preserve.items()})
            elif group == "milestones":
                if item.get("effect") != "flag_only":
                    raise ValueError("Only flag_only milestone effect is supported")
                entry["effect"] = "flag_only"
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
        for key in item["reset_actions"]:
            updated["action_levels"][key] = 0
        reward = item["reward_currency"]
        updated["balances"][reward] += Decimal(item["reward_amount"])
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
