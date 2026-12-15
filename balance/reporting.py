"""Summary, dependency edges and optional scientific plots."""
import json

from .model import build_model


def summarize(result):
    summary = {key: value for key, value in result.items() if key not in {"events", "samples"}}
    first_seen = {}
    counts = {}
    for event in result["events"]:
        key = f"{event['type']}/{event['id']}"
        first_seen.setdefault(key, event["time"])
        counts[key] = counts.get(key, 0) + 1
    milestones = list(result["milestones"].items())
    intervals = [
        {"from": previous, "to": current, "seconds": end - start}
        for (previous, start), (current, end) in zip(milestones, milestones[1:])
    ]
    return {**summary, "first_event_times": first_seen, "event_counts": counts,
            "milestone_intervals": intervals, "final": result["samples"][-1]}


def dependency_graph(config):
    model = build_model(config)
    nodes = set(model.currencies) | set(model.actions) | set(model.milestones) | set(model.prestiges)
    edges = []
    for item in (*model.actions.values(), *model.milestones.values(), *model.prestiges.values()):
        edges.extend((key, item.id, "requires") for key in item.requires)
    for action in model.actions.values():
        edges.extend((currency, action.id, "cost") for currency in action.cost)
        edges.extend((action.id, currency, "produces") for currency in action.production)
        edges.extend((action.id, currency, "multiplies rate") for currency in action.multiplier)
        edges.extend((action.id, target, "boosts producer") for target in action.boost_actions)
    for milestone in model.milestones.values():
        if milestone.action is not None:
            edges.append((milestone.action, milestone.id, f"level >= {milestone.action_level}"))
        else:
            edges.append((milestone.currency, milestone.id, "threshold"))
    for prestige in model.prestiges.values():
        edges.append((prestige.currency, prestige.id, "threshold"))
        edges.append((prestige.id, prestige.reward, "reward"))
        edges.extend((prestige.id, key, "resets") for key in (*prestige.reset_currencies, *prestige.reset_actions))
    for currency, targets in model.boost_by_balance.items():
        edges.extend((currency, target, "boosts rate") for target in targets)
    rows = [f"  {json.dumps(key)};" for key in sorted(nodes)]
    rows.extend(f"  {json.dumps(src)} -> {json.dumps(dst)} [label={json.dumps(label)}];"
                for src, dst, label in edges)
    return "\n".join(["digraph Economy {", *rows, "}"])


def plot_growth(result, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    samples = result["samples"]
    time = [float(row["time"]) for row in samples]
    figure, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 6), layout="constrained")
    for ax, field in zip(axes, ("balances", "rates")):
        for currency in samples[0][field]:
            values = [float((1 + row[field][currency]).log10()) for row in samples]
            ax.plot(time, values, label=currency)
        ax.set_ylabel(f"log10(1 + {field})")
        ax.grid(alpha=0.25)
        ax.legend()
    axes[-1].set_xlabel("Time (s)")
    figure.savefig(path)
    plt.close(figure)
