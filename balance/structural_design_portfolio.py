"""Bounded A/B/C structural design portfolio and explicit counterfactuals.

Uses the existing synthetic lifecycle runtime. No original-game parity, human
click saving, global optimality, or user approval is inferred.
"""
from copy import deepcopy
from decimal import Decimal
import argparse
import json
from pathlib import Path

from .model import amount, build_model, integer
from .structural_lifecycle import build_structure
from .automation_lifecycle_runtime import run_automation_lifecycle
from .structural_scenario_cli import _json_safe

GROUPS = {
    "currencies": "economy", "actions": "economy",
    "milestones": "structure", "layers": "structure",
    "automations": "structure", "resets": "structure",
}
EVENT_GROUP = {
    "milestone": "milestones", "layer_unlock": "layers",
    "layer_purchase": "layers", "automation_unlock": "automations",
    "automation_purchase": "automations", "automation_activation": "automations",
    "automatic_action": "automations", "automation_granted": "automations",
    "automation_speed_upgrade": "automations", "automation_speed_blocked": "automations",
    "manual_action_purchase": "actions",
    "scheduled_reset": "resets", "reset_cycle": "resets",
    "automatic_reset": "resets", "automatic_reset_cycle": "resets",
    "any_reset": "resets", "any_reset_cycle": "resets",
    "softcap": "currencies",
    "hardcap": "currencies",
}
ECONOMY_FIELDS = {
    "currencies": {"initial", "rate", "cap", "softcap_start", "softcap_power", "reset_to"},
    "actions": {"cost", "ratio", "max_level", "production", "multiplier",
                "boost_actions", "requires", "scaling_start", "scaling_ratio"},
}
MAX_RUNS = 100
MAX_EVALUATIONS = 300000


def _identifier(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 100:
        raise ValueError("Expected a nonempty identifier of at most 100 characters")
    return value


def _mapping(raw, group):
    return raw[GROUPS[group]].get(group, {})


def _prepare(raw):
    econ = raw["economy"]
    if (not isinstance(econ, dict)
            or set(econ) - {"currencies", "actions", "boost_by_balance", "precision"}
            or "currencies" not in econ):
        raise ValueError("Portfolio only supports the structural runtime economy fields")
    if not isinstance(raw["structure"], dict):
        raise ValueError("Structure must be an object")
    for group, fields in ECONOMY_FIELDS.items():
        entries = econ.get(group, {})
        if not isinstance(entries, dict):
            raise ValueError("Economy groups must be mappings")
        for ident, definition in entries.items():
            _identifier(ident)
            if not isinstance(definition, dict) or set(definition) - fields:
                raise ValueError("Unsupported economy definition field")
            if group == "actions" and ("cost" not in definition or definition.get("requires")):
                raise ValueError("Action cost is required; legacy milestone gates unsupported")
    model = build_model(econ)
    structure = build_structure(raw["structure"],
                                currencies=list(model.currencies), actions=list(model.actions))
    return model, structure


def _apply(base, changes):
    variant = deepcopy(base)
    for change in changes:
        variant[GROUPS[change["group"]]].setdefault(change["group"], {})[
            change["id"]] = deepcopy(change["definition"])
    return variant


def _goals_for(events, goals, raw):
    event_times = {}
    for event in events:
        event_times.setdefault((event["type"], event["id"]), []).append(event["time"])
        if event["type"] in {"scheduled_reset", "automatic_reset"}:
            event_times.setdefault(("any_reset", event["id"]), []).append(event["time"])
    results = []
    for goal in goals:
        typ, ident, n = goal["type"], goal["id"], goal["occurrence"]
        present = ident in _mapping(raw, EVENT_GROUP[typ])
        event_type = {"reset_cycle": "scheduled_reset", "automatic_reset_cycle": "automatic_reset",
                      "any_reset_cycle": "any_reset"}.get(typ, typ)
        times = event_times.get((event_type, ident), [])
        observed = None
        if len(times) >= n:
            observed = times[n - 1] - times[n - 2] if typ.endswith("_cycle") else times[n - 1]
        error = abs(observed - goal["target"]) if observed is not None else None
        results.append({
            **goal, "observed": observed, "absolute_error": error,
            "qualified": error is not None and error <= goal["tolerance"],
            "right_censored": present and observed is None,
            "content_absent": not present,
        })
    return results


def _normalize_schedule(rows, known, duration, step, *, resets):
    if not isinstance(rows, list) or len(rows) > 1000:
        raise ValueError("Schedules must contain at most 1000 entries")
    result, previous, seen = [], Decimal(0), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"time", "id"}:
            raise ValueError("Scheduled input needs exact time and id")
        ident, time = _identifier(row["id"]), amount(row["time"])
        if ident not in known or time > duration or time % step or time < previous:
            raise ValueError("Unknown, off-tick or unordered scheduled input")
        if resets and (time, ident) in seen:
            raise ValueError("Duplicate scheduled reset")
        seen.add((time, ident))
        previous = time
        result.append({"time": time, "id": ident})
    return result


def _normalize_automatic_resets(rows, known, step):
    if not isinstance(rows, list) or len(rows) > 32:
        raise ValueError("At most 32 explicit automatic reset rules")
    result, seen = [], set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", "earliest_time", "min_interval", "max_executions"}:
            raise ValueError("Invalid automatic reset rule")
        ident = _identifier(row["id"])
        earliest, interval = amount(row["earliest_time"]), amount(row["min_interval"])
        maximum = integer(row["max_executions"], 1)
        if (ident not in known or ident in seen or not interval
                or earliest % step or interval % step or maximum > 10000):
            raise ValueError("Unknown, duplicate, off-tick or unbounded automatic reset")
        seen.add(ident)
        result.append({"id": ident, "earliest_time": earliest,
                       "min_interval": interval, "max_executions": maximum})
    return result


def _run_policy(raw, prepared, policy, goals, currency, duration, step, ticks,
                accelerated, evaluation_limit):
    model, structure = prepared
    # Schedules may deliberately reference new candidate content. A baseline
    # lacking such content is ineligible, not silently given a different policy.
    missing = sorted({
        row["id"] for row in policy["manual_action_schedule"]
        if row["id"] not in model.actions
    } | {
        row["id"] for row in policy["reset_schedule"] + policy.get("automatic_reset_policy", [])
        if row["id"] not in structure["resets"]
    } | {
        row["id"] for row in policy.get("speed_upgrade_schedule", [])
        if row["id"] not in structure["automations"] or
        "speed_upgrade" not in structure["automations"][row["id"]]
    })
    status = "executed"
    if missing:
        status = "ineligible_missing_scheduled_content"
    else:
        try:
            result = run_automation_lifecycle(
                model, structure, duration, step,
                manual_action_schedule=policy["manual_action_schedule"],
                reset_schedule=policy["reset_schedule"],
                automatic_reset_policy=policy.get("automatic_reset_policy"),
                speed_upgrade_schedule=policy.get("speed_upgrade_schedule", []),
                auto_purchase=policy["auto_purchase"],
                auto_activate=policy["auto_activate"],
                accelerated=accelerated, max_ticks=max(1, ticks),
                max_evaluations=evaluation_limit, max_events=10000,
            )
        except ValueError as exc:
            if str(exc) == "Event is locked":
                status = "ineligible_scheduled_reset"
            elif str(exc) in {"Evaluation resource budget exceeded",
                             "Event resource budget exceeded"}:
                status = "budget_exhausted"
            else:
                raise
    if status != "executed":
        return {
            "status": status, "missing_scheduled_content": missing,
            "goal_observations": [
                {**goal, "observed": None, "absolute_error": None, "qualified": False,
                 "right_censored": False,
                 "content_absent": goal["id"] not in _mapping(raw, EVENT_GROUP[goal["type"]])}
                for goal in goals
            ],
            "terminal_balance": None, "terminal_action_levels": None,
            "manual_attempts": None, "manual_purchases": None,
            "automatic_actions": None, "automatic_purchased_levels": None, "reset_counts": None,
            "automatic_reset_counts": None, "scheduled_reset_count": None,
            "automation_speed_levels": None, "automation_speed_attempts": None,
            "automation_speed_purchases": None,
            "tick_evaluations": None,
            "manual_purchases_by_action": None,
            "automatic_purchased_levels_by_automation": None,
            "currency_ledger": None,
            "currency_conservation": None,
            "terminal_balances": None,
            "reset_transition_audits": None,
            "automation_lifecycle_stages": None,
            "post_reset_action_recovery": None,
            "post_reset_production_rate_recovery": None,
            "post_reset_credited_rate_recovery": None,
            "observed_structural_events": None,
        }
    return {
        "status": status, "missing_scheduled_content": [],
        "goal_observations": _goals_for(result["events"], goals, raw),
        "terminal_balance": result["state"]["balances"][currency],
        "terminal_action_levels": result["state"]["action_levels"],
        "manual_attempts": sum(result["manual_attempts"].values()),
        "manual_purchases": sum(result["manual_purchases"].values()),
        "automatic_actions": sum(result["executed_actions"].values()),
        "automatic_purchased_levels": sum(result["automatic_purchased_levels"].values()),
        "reset_counts": result["reset_counts"],
        "automatic_reset_counts": result["automatic_reset_counts"],
        "automation_speed_levels": result["automation_speed_levels"],
        "automation_speed_attempts": result["automation_speed_attempts"],
        "automation_speed_purchases": result["automation_speed_purchases"],
        "scheduled_reset_count": result["scheduled_reset_count"],
        "tick_evaluations": result["tick_evaluations"],
        "manual_purchases_by_action": result["manual_purchases"].copy(),
        "automatic_purchased_levels_by_automation": result["automatic_purchased_levels"].copy(),
        "currency_ledger": result["currency_ledger"],
        "currency_conservation": result["currency_conservation"],
        "terminal_balances": result["state"]["balances"].copy(),
        "reset_transition_audits": result["reset_transition_audits"],
        "automation_lifecycle_stages": result["automation_lifecycle_stages"],
        "post_reset_action_recovery": result["post_reset_action_recovery"],
        "post_reset_production_rate_recovery": result["post_reset_production_rate_recovery"],
        "post_reset_credited_rate_recovery": result["post_reset_credited_rate_recovery"],
        "observed_structural_events": {
            kind: sorted({event["id"] for event in result["events"]
                          if event["type"] == kind})
            for kind in ("milestone", "layer_unlock", "automation_unlock",
                         "automation_purchase", "automation_granted",
                         "automation_activation", "automatic_action",
                         "scheduled_reset", "automatic_reset")
        },
    }


def _summarize(raw, prepared, policies, goals, currency, duration, step, ticks,
               accelerated, evaluation_limit):
    reports = {
        policy["id"]: _run_policy(
            raw, prepared, policy, [g for g in goals if g["policy"] == policy["id"]],
            currency, duration, step, ticks, accelerated, evaluation_limit)
        for policy in policies
    }
    observations = [g for p in reports.values() for g in p["goal_observations"]]
    complete = all(p["status"] == "executed" for p in reports.values())
    observed = all(g["observed"] is not None for g in observations)
    return {
        "qualified": complete and all(g["qualified"] for g in observations),
        "total_absolute_timing_error": (
            sum((g["absolute_error"] for g in observations), Decimal(0))
            if complete and observed else None),
        "worst_policy_terminal_balance": (
            min(p["terminal_balance"] for p in reports.values()) if complete else None),
        "policies": reports,
    }


def _difference(left, right):
    """Observed left-minus-right; missing/failed runs never become zero."""
    result = {}
    for ident, lp in left["policies"].items():
        rp = right["policies"][ident]
        if lp["status"] != "executed" or rp["status"] != "executed":
            result[ident] = None
            continue
        result[ident] = {
            "terminal_balance_delta": lp["terminal_balance"] - rp["terminal_balance"],
            "manual_attempt_delta": lp["manual_attempts"] - rp["manual_attempts"],
            "automatic_action_delta": lp["automatic_actions"] - rp["automatic_actions"],
            "goal_time_deltas": [
                {"type": a["type"], "id": a["id"], "occurrence": a["occurrence"],
                 "left_observed": a["observed"], "right_observed": b["observed"],
                 "delta": a["observed"] - b["observed"]
                 if a["observed"] is not None and b["observed"] is not None else None}
                for a, b in zip(lp["goal_observations"], rp["goal_observations"])
            ],
        }
    return result


def evaluate_design_portfolio(spec):
    required = {"scenario", "policies", "goals", "terminal_currency", "candidates"}
    if (not isinstance(spec, dict) or not required <= set(spec)
            or set(spec) - required - {"ablate", "accelerated", "max_evaluations_per_run"}):
        raise ValueError("Invalid structural portfolio fields")
    base = spec["scenario"]
    if not isinstance(base, dict) or set(base) != {"economy", "structure", "duration", "step"}:
        raise ValueError("Scenario requires economy, structure, duration and step")
    base_model, base_structure = _prepare(base)
    currency = _identifier(spec["terminal_currency"])
    if currency not in base_model.currencies:
        raise ValueError("Terminal currency must exist in baseline")
    duration, step = amount(base["duration"]), amount(base["step"])
    if not step or duration % step:
        raise ValueError("Duration must be tick-aligned")
    ticks = int(duration // step)
    if ticks > 100000000:
        raise ValueError("Horizon tick limit exceeded")
    ablate, accelerated = spec.get("ablate", True), spec.get("accelerated", True)
    if not isinstance(ablate, bool) or not isinstance(accelerated, bool):
        raise ValueError("Execution switches must be boolean")
    limit = min(ticks + 1, integer(spec.get("max_evaluations_per_run", 100000), 1))
    if not accelerated and limit < ticks + 1:
        raise ValueError("Fixed tick run exceeds evaluation limit")

    candidates = spec["candidates"]
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 12:
        raise ValueError("Supply one to twelve candidate portfolios")
    variants, names = [], {"baseline"}
    for candidate in candidates:
        if not isinstance(candidate, dict) or set(candidate) != {"id", "changes"}:
            raise ValueError("Candidate requires exact id and changes")
        ident = _identifier(candidate["id"])
        if ident in names:
            raise ValueError("Duplicate candidate identifier")
        names.add(ident)
        changes = candidate["changes"]
        if not isinstance(changes, list) or not 1 <= len(changes) <= 8:
            raise ValueError("Each candidate needs one to eight changes")
        edited, added, touched = [], [], set()
        for change in changes:
            if (not isinstance(change, dict)
                    or set(change) != {"group", "id", "definition"}
                    or change["group"] not in GROUPS or not isinstance(change["definition"], dict)):
                raise ValueError("Invalid candidate change")
            group, key = change["group"], _identifier(change["id"])
            if (group, key) in touched:
                raise ValueError("Duplicate candidate change target")
            touched.add((group, key))
            entries = _mapping(base, group)
            if key in entries:
                if entries[key] == change["definition"]:
                    raise ValueError("No-op change is not a design candidate")
                edited.append((group, key))
            else:
                added.append((group, key))
        variant = _apply(base, changes)
        prepared = _prepare(variant)
        variants.append({
            "id": ident, "changes": changes, "scenario": variant,
            "prepared": prepared, "class": "C" if edited and added else "A" if edited else "B",
        })

    policies = spec["policies"]
    if not isinstance(policies, list) or not 1 <= len(policies) <= 4:
        raise ValueError("Supply one to four declared policies")
    all_scenarios = [base] + [v["scenario"] for v in variants]
    known = {group: set().union(*(_mapping(raw, group) for raw in all_scenarios))
             for group in GROUPS}
    normalized_policies, policy_ids = [], set()
    for policy in policies:
        if (not isinstance(policy, dict)
                or not {"id", "auto_purchase", "auto_activate",
                        "manual_action_schedule", "reset_schedule"} <= set(policy)
                or set(policy) - {"id", "auto_purchase", "auto_activate",
                                  "manual_action_schedule", "reset_schedule",
                                  "automatic_reset_policy", "speed_upgrade_schedule"}):
            raise ValueError("Policy requires explicit switches and schedules")
        ident = _identifier(policy["id"])
        if (ident in policy_ids or not isinstance(policy["auto_purchase"], bool)
                or not isinstance(policy["auto_activate"], bool)):
            raise ValueError("Duplicate or invalid policy")
        policy_ids.add(ident)
        normalized_policies.append({
            **policy,
            "manual_action_schedule": _normalize_schedule(
                policy["manual_action_schedule"], known["actions"], duration, step, resets=False),
            "reset_schedule": _normalize_schedule(
                policy["reset_schedule"], known["resets"], duration, step, resets=True),
            "automatic_reset_policy": _normalize_automatic_resets(
                policy.get("automatic_reset_policy", []), known["resets"], step),
            "speed_upgrade_schedule": _normalize_schedule(
                policy.get("speed_upgrade_schedule", []), known["automations"],
                duration, step, resets=False),
        })
    raw_goals = spec["goals"]
    if not isinstance(raw_goals, list) or not 1 <= len(raw_goals) <= 24:
        raise ValueError("Supply one to twenty-four policy-specific goals")
    goals, goal_keys = [], set()
    for goal in raw_goals:
        if (not isinstance(goal, dict)
                or set(goal) != {"policy", "type", "id", "occurrence", "target", "tolerance"}
                or goal["policy"] not in policy_ids or goal["type"] not in EVENT_GROUP):
            raise ValueError("Invalid timing goal")
        ident = _identifier(goal["id"])
        n = integer(goal["occurrence"], 2 if goal["type"].endswith("_cycle") else 1)
        key = (goal["policy"], goal["type"], ident, n)
        if ident not in known[EVENT_GROUP[goal["type"]]] or key in goal_keys:
            raise ValueError("Unknown or duplicate goal target")
        goal_keys.add(key)
        goals.append({**goal, "target": amount(goal["target"]),
                      "tolerance": amount(goal["tolerance"])})
    if {g["policy"] for g in goals} != policy_ids:
        raise ValueError("Each policy needs at least one timing goal")
    run_count = len(policies) * (1 + len(variants) + (
        sum(len(v["changes"]) for v in variants) if ablate else 0))
    if run_count > MAX_RUNS or run_count * limit > MAX_EVALUATIONS:
        raise ValueError("Portfolio resource budget exceeded")

    def summarize(raw, prepared):
        return _summarize(raw, prepared, normalized_policies, goals, currency,
                          duration, step, ticks, accelerated, limit)

    baseline = {"id": "baseline", "class": "baseline", "changes": [],
                **summarize(base, (base_model, base_structure))}
    rows = []
    for variant in variants:
        row = {"id": variant["id"], "class": variant["class"],
               "changes": deepcopy(variant["changes"]),
               **summarize(variant["scenario"], variant["prepared"])}
        row["relative_to_baseline"] = _difference(row, baseline)
        row["ablations"] = []
        if ablate:
            for index, change in enumerate(variant["changes"]):
                without = _apply(base, variant["changes"][:index] + variant["changes"][index + 1:])
                entry = {"group": change["group"], "id": change["id"]}
                try:
                    prepared = _prepare(without)
                except (ValueError, KeyError) as exc:
                    entry.update(status="invalid_counterfactual_dependency",
                                 diagnostic=str(exc), comparison=None)
                else:
                    counter = summarize(without, prepared)
                    entry.update(status="evaluated", without=counter,
                                 comparison=_difference(row, counter))
                row["ablations"].append(entry)
        rows.append(row)

    all_rows = [baseline] + rows
    qualified = [row for row in all_rows if row["qualified"]]
    for row in all_rows:
        row["pareto_front"] = row["qualified"] and not any(
            other is not row
            and other["total_absolute_timing_error"] <= row["total_absolute_timing_error"]
            and other["worst_policy_terminal_balance"] >= row["worst_policy_terminal_balance"]
            and (other["total_absolute_timing_error"] < row["total_absolute_timing_error"]
                 or other["worst_policy_terminal_balance"] > row["worst_policy_terminal_balance"])
            for other in qualified
        )
    frontier = sorted((r for r in qualified if r["pareto_front"]), key=lambda r: (
        r["total_absolute_timing_error"], -r["worst_policy_terminal_balance"],
        r["id"] != "baseline", r["id"]))
    selected = frontier[0]["id"] if frontier else None
    recommendation = (deepcopy(base) if selected == "baseline" else
                      deepcopy(next(v["scenario"] for v in variants if v["id"] == selected))
                      if selected is not None else None)
    return {
        "status": "qualified_hypothetical_portfolio" if frontier else "no_qualified_candidate",
        "baseline": baseline, "candidate_results": rows,
        "frontier_ids": [r["id"] for r in frontier],
        "recommended_id": selected, "recommended_scenario": recommendation,
        "policies": normalized_policies, "terminal_currency": currency,
        "maximum_policy_runs": run_count, "reserved_evaluations": run_count * limit,
        "observed_human_input_seconds": None, "human_clicks_saved": None,
        "original_game_parity_verified": False, "new_content_user_approved": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Finite user-declared edits and additions only; A edits existing definitions, "
            "B adds definitions, C mixes them. Explicit automatic reset policies are evaluated; "
            "speed purchase schedules and policy parameters are exogenous, not optimized. "
            "Single-change counterfactuals can be structurally invalid. Pareto ordering "
            "minimizes goal timing error and maximizes worst declared policy terminal balance; "
            "no global optimum or source-game parity is claimed."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    spec = json.loads(args.specification.read_text(encoding="utf-8"), parse_float=Decimal)
    payload = json.dumps(evaluate_design_portfolio(spec), default=_json_safe,
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
