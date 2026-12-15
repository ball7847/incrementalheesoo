"""Proof-by-state-delta for the limited synthetic prestige/reset contract.

A per-target before/after observation is built only from actually executed
reset transitions. It never infers a player's reset time from source files.
"""
from decimal import Decimal

from .structural_lifecycle import eligible

GROUPS = (
    ("reset_currencies", "preserve_if", "balances", "currency"),
    ("reset_actions", "preserve_actions_if", "action_levels", "action"),
    ("reset_milestones", "preserve_milestones_if", "milestones", "milestone"),
    ("reset_layers", "preserve_layers_if", "layers", "layer"),
    ("reset_automations", "preserve_automations_if", "purchased_automations", "automation"),
)


def audit_reset_state_transition(structure, before, after, ident, *, time, kind):
    if kind not in {"scheduled_reset", "automatic_reset"}:
        raise ValueError("Unknown executed reset type")
    if ident not in structure["resets"]:
        raise ValueError("Unknown reset contract")
    rule = structure["resets"][ident]
    targets = []
    # A reset must modify only declared targets, plus the explicit reward
    # and the count for this exact reset. Verify the complete state.
    expected = {key: (value.copy() if isinstance(value, (dict, set)) else value)
                for key, value in before.items()}
    for field, condition_field, state_field, group in GROUPS:
        for target in rule[field]:
            conditions = rule[condition_field].get(target)
            keep = conditions is not None and eligible(before, conditions)
            if state_field == "balances":
                pre = before[state_field][target]
                post = pre if keep else Decimal(0)
                expected[state_field][target] = post
            elif state_field == "action_levels":
                pre = before[state_field][target]
                post = pre if keep else 0
                expected[state_field][target] = post
            else:
                pre = target in before[state_field]
                post = pre if keep else False
                if not keep:
                    expected[state_field].discard(target)
                # If an owned automation is reset, its active state is also lost.
                if group == "automation" and not keep:
                    expected["active_automations"].discard(target)
            observed = (after[state_field][target] if state_field in ("balances", "action_levels")
                        else target in after[state_field])
            if observed != post:
                raise ValueError("Reset preservation contract mismatch: " + group + "/" + target)
            targets.append({
                "group": group, "id": target, "condition_declared": conditions is not None,
                "condition_met": keep, "before": pre, "after": observed,
                "preserved": keep, "changed": pre != observed,
            })
    reward = rule["reward_currency"]
    reward_amount = after["balances"][reward] - before["balances"][reward]
    if reward_amount < 0:
        raise ValueError("Reset reward must be nonnegative")
    if "reward_formula" not in rule and reward_amount != Decimal(rule["reward_amount"]):
        raise ValueError("Static reset reward mismatch")
    expected["balances"][reward] += reward_amount
    expected["reset_counts"][ident] = before["reset_counts"].get(ident, 0) + 1
    if after != expected:
        raise ValueError("Reset mutated undeclared state or unexpected field")
    return {
        "time": time, "kind": kind, "reset_id": ident,
        "count": after["reset_counts"][ident],
        "reward_currency": reward, "reward_observed": reward_amount,
        "reward_formula_present": "reward_formula" in rule,
        "targets": targets, "all_target_transitions_match": True,
        "undeclared_state_unchanged": True,
        "source_game_parity_verified": False,
    }
