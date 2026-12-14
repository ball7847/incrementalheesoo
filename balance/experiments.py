"""Parameter experiments for explicitly scoped simulation targets."""
from copy import deepcopy
from itertools import product

from .engine import Policy, run
from .model import amount, build_model, integer


def configured_run(config, mode=None, *, record_samples=True):
    settings = config["simulation"]
    options = settings.get("policy", {})
    policy = Policy(
        priority=tuple(options.get("priority", ())), mode=mode or options.get("mode", "priority"),
        activate_at=options.get("activate_at", 0), requires=options.get("requires"),
        manual_interval=options.get("manual_interval", 1),
        max_per_step=options.get("max_per_step", 100),
        action_earliest_at=options.get("action_earliest_at", {}),
    )
    return run(build_model(config), policy, settings["duration"], settings["step"],
               record_samples=record_samples,
               prestige_gate_mode=settings.get("prestige_gate_mode", "current_balance"))


def replace_number(config, path, value=None, *, factor=None):
    if not path.startswith("/") or (value is None) == (factor is None):
        raise ValueError("Pass an absolute JSON Pointer and exactly one replacement operation")
    clone = deepcopy(config)
    parts = [part.replace("~1", "/").replace("~0", "~") for part in path[1:].split("/")]
    location = clone
    for part in parts[:-1]:
        location = location[part]
    key = parts[-1]
    original = amount(location[key])
    replacement = amount(value) if factor is None else original * amount(factor)
    # Integer schema fields, such as maximum levels, retain their type.
    location[key] = int(replacement) if isinstance(location[key], int) and replacement == replacement.to_integral_value() else replacement
    return clone


def goal_time(config, target):
    if target not in config.get("milestones", {}):
        raise ValueError(f"Unknown goal milestone: {target}")
    return configured_run(config, record_samples=False)["milestones"].get(target)


def sensitivity(config, target, factors):
    if not 1 <= len(factors) <= 8:
        raise ValueError("Specify between one and eight distinct parameters")
    baseline = goal_time(config, target)
    rows = []
    for combination in product([False, True], repeat=len(factors)):
        case = config
        chosen = {}
        for active, (path, factor) in zip(combination, factors.items()):
            if active:
                case = replace_number(case, path, factor=factor)
                chosen[path] = amount(factor)
        time = goal_time(case, target) if chosen else baseline
        rows.append({
            "factors": chosen, "time": time,
            "delta": time - baseline if time is not None and baseline is not None else None,
        })
    interactions = []
    baseline_row = next(row for row in rows if not row["factors"])
    single = {next(iter(row["factors"])): row["time"] for row in rows if len(row["factors"]) == 1}
    for row in rows:
        parameters = list(row["factors"])
        if len(parameters) != 2:
            continue
        a, b = parameters
        values = (row["time"], single[a], single[b], baseline_row["time"])
        if None not in values:
            both, first, second, initial = values
            interactions.append({"parameters": parameters, "time_interaction": both - first - second + initial})
    return {"target": target, "baseline": baseline, "cases": rows, "interactions": interactions}


def fit_deadline(config, target, deadline, path, lower, upper, *, iterations=32, samples=9):
    deadline, low, high = amount(deadline), amount(lower), amount(upper)
    integer(iterations, 1)
    integer(samples, 2)
    if high <= low or deadline > amount(config["simulation"]["duration"]):
        raise ValueError("Expected an ordered bracket and a deadline inside the simulation horizon")

    def evaluate(value):
        time = goal_time(replace_number(config, path, value=value), target)
        return time is not None and time <= deadline, time

    width = high - low
    scan = []
    for index in range(samples):
        value = low + width * index / (samples - 1)
        success, time = evaluate(value)
        scan.append({"value": value, "success": success, "time": time})
    if scan[0]["success"] == scan[-1]["success"]:
        raise ValueError("Bracket endpoints must disagree on meeting the deadline")
    improving = scan[-1]["success"]
    order = [entry["success"] for entry in scan]
    if order != sorted(order, reverse=not improving):
        raise ValueError("Sampled outcomes are nonmonotone for this policy and bracket")

    for _ in range(iterations):
        mid = (low + high) / 2
        if mid in (low, high):
            break
        success, _ = evaluate(mid)
        if success == improving:
            high = mid
        else:
            low = mid
    solution = high if improving else low
    return {"target": target, "deadline": deadline, "path": path, "value": solution,
            "time": evaluate(solution)[1], "boundary": [low, high],
            "higher_helps": improving, "monotonic_samples": scan}
