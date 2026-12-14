"""Explicit target labels for milestone and Nth original model event pacing.

These are *user-created balance engine* event times, not native source-game
evidence, wall clock timings, or promises of global optimum.
"""
import re

_EVENT_GOAL = re.compile(r"^(purchase|prestige):([^#]+)#([1-9][0-9]*)$")


def validate_goal(config, label):
    """Return (kind, id, ordinal) or raise for malformed/unregistered targets."""
    if label in config.get("milestones", {}):
        return ("milestone", label, 1)
    match = _EVENT_GOAL.fullmatch(label)
    if not match:
        raise ValueError(f"Unknown goal milestone or event: {label}")
    kind, identifier, ordinal_text = match.groups()
    registry = "actions" if kind == "purchase" else "prestiges"
    if identifier not in config.get(registry, {}):
        raise ValueError(f"Unknown {kind} target: {identifier}")
    ordinal = int(ordinal_text)
    if ordinal > 50:
        raise ValueError("Event occurrence must be between 1 and 50")
    return (kind, identifier, ordinal)


def goal_times(result, validated):
    """Lookup first milestone or Nth purchase/prestige for each requested label."""
    indexed = {}
    for event in result["events"]:
        if event.get("type") not in ("purchase", "prestige"):
            continue
        key = (event["type"], event["id"])
        indexed.setdefault(key, []).append(event["time"])
    return {
        label: (
            result["milestones"].get(identifier)
            if kind == "milestone"
            else (indexed.get((kind, identifier), [])[ordinal - 1]
                  if len(indexed.get((kind, identifier), [])) >= ordinal else None)
        )
        for label, (kind, identifier, ordinal) in validated.items()
    }
