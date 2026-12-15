"""Bounded explicit template grid for structural design portfolios.

No code evaluation, invented source rules or unbounded global search. Each
parameter value and structural object comes from user-supplied templates.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from math import prod
from pathlib import Path

from .structural_design_portfolio import GROUPS, evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

MAX_GRID = 12


def _identifier(value, *, limit=100):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("Invalid template identifier")
    return value


def _read_node(node, token):
    if isinstance(node, dict) and isinstance(token, str) and token in node:
        return node[token]
    if isinstance(node, list) and type(token) is int and 0 <= token < len(node):
        return node[token]
    raise ValueError("Parameter path must select an existing template field")


def _set_path(definition, path, value):
    if not isinstance(path, list) or not 1 <= len(path) <= 8:
        raise ValueError("Parameter path must have one to eight existing field components")
    node = definition
    for token in path[:-1]:
        node = _read_node(node, token)
    _read_node(node, path[-1])
    node[path[-1]] = deepcopy(value)


def _same_or_prefix(a, b):
    return a == b[:len(a)] or b == a[:len(b)]


def _template(bundle):
    if not isinstance(bundle, dict) or set(bundle) != {"id", "changes", "axes"}:
        raise ValueError("Bundle requires exact id/changes/axes")
    ident = _identifier(bundle["id"], limit=80)
    changes, axes = bundle["changes"], bundle["axes"]
    if not isinstance(changes, list) or not 1 <= len(changes) <= 8:
        raise ValueError("Bundle must define one to eight changes")
    seen = set()
    for change in changes:
        if (not isinstance(change, dict)
                or set(change) != {"group", "id", "definition"}
                or change["group"] not in GROUPS
                or not isinstance(change["definition"], dict)):
            raise ValueError("Invalid bundle change definition")
        key = (change["group"], _identifier(change["id"]))
        if key in seen:
            raise ValueError("Repeated bundle change target")
        seen.add(key)
    if not isinstance(axes, list) or len(axes) > 6:
        raise ValueError("At most six axes per bundle")
    names, paths = set(), []
    for axis in axes:
        if (not isinstance(axis, dict)
                or set(axis) != {"id", "change_index", "path", "values"}):
            raise ValueError("Invalid parameter axis")
        aid = _identifier(axis["id"])
        idx, path, values = axis["change_index"], axis["path"], axis["values"]
        if aid in names or type(idx) is not int or not 0 <= idx < len(changes):
            raise ValueError("Duplicate axis or invalid change_index")
        names.add(aid)
        if not isinstance(values, list) or not 1 <= len(values) <= MAX_GRID:
            raise ValueError("Each axis needs one to twelve explicit values")
        if any(v == other for i, v in enumerate(values) for other in values[:i]):
            raise ValueError("Duplicate parameter values")
        # Check the path before enumeration and disallow order-sensitive
        # overlapping parent/child substitutions.
        _set_path(deepcopy(changes[idx]["definition"]), path, values[0])
        if any(i == idx and _same_or_prefix(p, path) for i, p in paths):
            raise ValueError("Overlapping parameter paths")
        paths.append((idx, path))
    return ident, changes, axes, prod(len(a["values"]) for a in axes)


def generate_design_candidates(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio", "bundles"}:
        raise ValueError("Expected portfolio template and parameter bundles")
    base = spec["portfolio"]
    if not isinstance(base, dict) or "candidates" in base or "scenario" not in base:
        raise ValueError("Portfolio template must omit candidates")
    scenario = base["scenario"]
    if (not isinstance(scenario, dict) or not isinstance(scenario.get("economy"), dict)
            or not isinstance(scenario.get("structure"), dict)):
        raise ValueError("Missing baseline economy/structure")
    bundles = spec["bundles"]
    if not isinstance(bundles, list) or not 1 <= len(bundles) <= MAX_GRID:
        raise ValueError("One to twelve template bundles required")
    prepared = [_template(bundle) for bundle in bundles]
    if len({b[0] for b in prepared}) != len(prepared):
        raise ValueError("Duplicate template bundle ID")
    grid_size = sum(b[3] for b in prepared)
    if grid_size > MAX_GRID:
        raise ValueError("Cartesian candidate budget exceeded; no partial truncation")
    candidates, assignments, omitted = [], {}, []
    for ident, changes, axes, _ in prepared:
        for index, values in enumerate(product(*(a["values"] for a in axes)), 1):
            candidate_id = f"{ident}--{index:03d}"
            variant = deepcopy(changes)
            params = {}
            for axis, value in zip(axes, values):
                _set_path(variant[axis["change_index"]]["definition"], axis["path"], value)
                params[axis["id"]] = deepcopy(value)
            assignment = {"bundle": ident, "parameters": params}
            # The baseline is evaluated separately. Strip exact raw no-op
            # changes rather than misclassifying a mixed design as C.
            actual = []
            for change in variant:
                group = scenario[GROUPS[change["group"]]].get(change["group"], {})
                if not isinstance(group, dict):
                    raise ValueError("Baseline object groups must be mappings")
                if group.get(change["id"]) != change["definition"] or change["id"] not in group:
                    actual.append(change)
            if not actual:
                omitted.append({"id": candidate_id, **assignment, "reason": "exact_baseline_noop"})
                continue
            duplicate = next((c["id"] for c in candidates if c["changes"] == actual), None)
            if duplicate is not None:
                omitted.append({"id": candidate_id, **assignment,
                                "reason": "exact_duplicate", "equivalent_candidate": duplicate})
                continue
            candidates.append({"id": candidate_id, "changes": actual})
            assignments[candidate_id] = assignment
    if not candidates:
        raise ValueError("No non-baseline candidate remains")
    return {"portfolio": {**deepcopy(base), "candidates": candidates},
            "enumerated_grid_count": grid_size, "generated_candidate_count": len(candidates),
            "assignments": assignments, "omitted": omitted}


def evaluate_template_grid(spec):
    generated = generate_design_candidates(spec)
    report = evaluate_design_portfolio(generated["portfolio"])
    selected = report["recommended_id"]
    return {
        "status": "bounded_structural_template_grid",
        "enumerated_grid_count": generated["enumerated_grid_count"],
        "generated_candidate_count": generated["generated_candidate_count"],
        "assignments": generated["assignments"], "omitted": generated["omitted"],
        "recommended_parameters": generated["assignments"].get(selected),
        "portfolio_result": report,
        "automatic_balance_ready": False, "new_content_user_approved": False,
        "original_game_parity_verified": False,
        "caveat": "All finite parameter values and content templates are explicitly supplied; "
                  "not unconstrained content invention or proof of optimality.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    payload = json.dumps(evaluate_template_grid(spec), default=_json_safe,
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
