"""Static dependency and economic input audit for declared synthetic structures.

A source reference is a dependency, NOT proof of an attainable threshold.
Cycles are structural prerequisite deadlocks only under empty unlock state.
"""
import argparse
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path

from .model import amount, build_model
from .structural_lifecycle import build_structure
from .structural_scenario_cli import _json_safe

GROUPS = ("milestones", "layers", "automations", "resets")
EDGE_KINDS = {
    "milestone_achieved": "milestones",
    "layer_unlocked": "layers",
    "reset_count_at_least": "resets",
}


def _components(graph):
    """Tarjan SCC; deterministic stable ordering."""
    count = 0
    stack, on_stack, indices, lows, found = [], set(), {}, {}, []

    def visit(node):
        nonlocal count
        indices[node] = lows[node] = count
        count += 1
        stack.append(node)
        on_stack.add(node)
        for target in sorted(graph[node]):
            if target not in indices:
                visit(target)
                lows[node] = min(lows[node], lows[target])
            elif target in on_stack:
                lows[node] = min(lows[node], indices[target])
        if lows[node] == indices[node]:
            component = []
            while True:
                member = stack.pop()
                on_stack.remove(member)
                component.append(member)
                if member == node:
                    break
            found.append(sorted(component))

    for key in sorted(graph):
        if key not in indices:
            visit(key)
    return sorted(found)


def audit_structural_dependencies(spec):
    if not isinstance(spec, dict) or set(spec) != {"scenario"}:
        raise ValueError("Expected a single scenario")
    raw = spec["scenario"]
    if not isinstance(raw, dict) or not {"economy", "structure"} <= set(raw):
        raise ValueError("Economy and structure are required")
    model = build_model(raw["economy"])
    structure = build_structure(
        raw["structure"], currencies=list(model.currencies),
        actions=list(model.actions))
    keys = {group: {key: f"{group}/{key}" for key in structure[group]}
            for group in GROUPS}
    graph = {name: set() for group in GROUPS for name in keys[group].values()}
    conditions, dependents = {}, defaultdict(set)
    for group in GROUPS:
        for ident, item in structure[group].items():
            node = keys[group][ident]
            conditions[node] = item["requires"]
            for condition in item["requires"]:
                referenced = EDGE_KINDS.get(condition["type"])
                # Zero reset cycles are satisfied even in the initial state.
                # They must not induce a graph edge (especially self cycles).
                if (condition["type"] == "reset_count_at_least" and
                        amount(condition["value"]) == 0):
                    continue
                if referenced:
                    dependency = keys[referenced][condition["id"]]
                    graph[node].add(dependency)
                    dependents[dependency].add(node)
    components = _components(graph)
    cycles = [members for members in components if len(members) > 1
              or members[0] in graph[members[0]]]
    cyclic = set().union(*cycles) if cycles else set()
    # A node that needs a cycle is not reachable from an empty unlock state.
    # This is structural prerequisite closure, NOT economic attainability.
    blocked = set(cyclic)
    changed = True
    while changed:
        before = len(blocked)
        blocked.update(node for node, refs in graph.items() if refs & blocked)
        changed = len(blocked) != before

    # Sources are syntactically declared, not proof their output can be purchased.
    sources = defaultdict(set)
    for ident, currency in model.currencies.items():
        if currency.initial > 0:
            sources[ident].add("initial_balance")
        if currency.rate > 0:
            sources[ident].add("base_production")
    for action in model.actions.values():
        for ident, value in action.production.items():
            if value > 0:
                sources[ident].add(f"action/{action.id}")
    for ident, reset in structure["resets"].items():
        sources[reset["reward_currency"]].add(f"resets/{ident}")
    currency_rows = [{
        "currency": ident,
        "declared_sources": sorted(sources[ident]),
        "no_declared_positive_source": not bool(sources[ident]),
        "economic_attainability_proven": False,
    } for ident in model.currencies]
    rows = []
    for group in GROUPS:
        for ident in structure[group]:
            node = keys[group][ident]
            dependencies = sorted(graph[node])
            rows.append({
                "node": node, "kind": group, "id": ident,
                "structural_dependencies": dependencies,
                "dependents": sorted(dependents[node]),
                "condition_count": len(conditions[node]),
                "potential_prerequisite_deadlock": node in blocked,
                "direct_cycle_member": node in cyclic,
                "economically_reachable_proven": False,
            })
    return {
        "status": "synthetic_static_dependency_audit",
        "nodes": rows, "cycles": cycles,
        "potential_prerequisite_deadlock_nodes": sorted(blocked),
        "currencies": currency_rows,
        "original_game_parity_verified": False,
        "actual_timing_observed": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Static AND-prerequisite analysis with initially empty milestone/layer/"
            "reset history. Cycle members and their dependents are potentially "
            "deadlocked; thresholds, resource costs, reset scheduling, offline "
            "behavior and player policies are not simulated. Missing declared "
            "positive resource source is a model warning, not a statement about "
            "the original game's economy."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    data = json.dumps(audit_structural_dependencies(spec), default=_json_safe,
                      ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
