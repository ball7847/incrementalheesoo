"""Execute a user-specified sequence of structural reset transitions.

The sequence and its order must be explicit. No game-specific cascade logic,
timing or player optimality is inferred by this module.
"""
from copy import deepcopy
from .structural_lifecycle import apply_structure_event


def apply_explicit_reset_sequence(structure, state, reset_order, *, max_resets=100):
    if not isinstance(reset_order, list) or not reset_order:
        raise ValueError("Provide at least one reset in execution order")
    if (isinstance(max_resets, bool) or not isinstance(max_resets, int)
            or max_resets < 1 or len(reset_order) > max_resets):
        raise ValueError("Reset execution budget exceeded")
    if len(reset_order) != len(set(reset_order)):
        raise ValueError("Repeated reset ID in a single cascade is unsupported")
    if any(key not in structure["resets"] for key in reset_order):
        raise ValueError("Unknown reset in cascade")
    # All intermediate changes stay local, so callers never receive a
    # partially-mutated input state on later-step failure.
    working = deepcopy(state)
    changes = []
    for position, ident in enumerate(reset_order):
        before = deepcopy(working)
        working = apply_structure_event(structure, working, "resets", ident)
        changes.append({
            "sequence_index": position,
            "reset_id": ident,
            "before_balances": before["balances"],
            "after_balances": deepcopy(working["balances"]),
            "before_action_levels": before["action_levels"],
            "after_action_levels": deepcopy(working["action_levels"]),
            "before_milestones": sorted(before["milestones"]),
            "after_milestones": sorted(working["milestones"]),
            "before_layers": sorted(before["layers"]),
            "after_layers": sorted(working["layers"]),
            "before_active_automations": sorted(before["active_automations"]),
            "after_active_automations": sorted(working["active_automations"]),
            "reset_count_after": working["reset_counts"][ident],
        })
    return {
        "state": working,
        "reset_events": changes,
        "sequence_was_explicit": True,
        "source_game_order_verified": False,
        "automatic_balance_ready": False,
    }
