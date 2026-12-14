"""Explicit target labels for milestone and Nth original model event pacing.

These are *user-created balance engine* event times, not native source-game
evidence, wall clock timings, or promises of global optimum.
"""
import re

_EVENT_GOAL = re.compile(r"^(purchase|prestige|cycle):([^#]+)#([1-9][0-9]*)$")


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
    """Lookup milestone, Nth event or consecutive Prestige interval in game seconds."""
    indexed = {}
    for event in result["events"]:
        if event.get("type") not in ("purchase", "prestige"):
            continue
        key = (event["type"], event["id"])
        indexed.setdefault(key, []).append(event["time"])
    output = {}
    for label, (kind, identifier, ordinal) in validated.items():
        if kind == "milestone":
            output[label] = result["milestones"].get(identifier)
        elif kind == "cycle":
            # cycle:ascend#1 means 1st-to-2nd reset, not start-to-1st.
            times = indexed.get(("prestige", identifier), [])
            output[label] = times[ordinal] - times[ordinal - 1] if len(times) > ordinal else None
        else:
            times = indexed.get((kind, identifier), [])
            output[label] = times[ordinal - 1] if len(times) >= ordinal else None
    return output
