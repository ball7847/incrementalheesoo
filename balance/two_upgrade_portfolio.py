"""Bounded two-upgrade portfolio design with actual original TPT baseline gate.

All proposed content is hypothetical. Never assert that the modified original
browser game was run. Search explicitly sampled upgrade candidates only.
"""
from collections import Counter
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING
from itertools import combinations
from pathlib import Path

from .experiments import configured_run
from .goal_events import goal_times, validate_goal
from .model import amount, build_model, integer, load_config
from .tpt_upgrade_recommend import tpt_original_upgrade_recommend
from .upgrade_recommend import (
    _policy, _purchase_effects, _stamp, recommend_unlock_upgrade,
)

_ROOT = Path(__file__).resolve().parents[1]


def _two_upgrade_model(config, proposals):
    out = deepcopy(config)
    for index, proposal in enumerate(proposals, start=1):
        unlock_id = f"__bundle_unlock_{index}"
        upgrade_id = f"__bundle_upgrade_{index}"
        if unlock_id in out.get("milestones", {}) or upgrade_id in out.get("actions", {}):
            raise ValueError("Reserved bundle ID already registered")
        price = proposal["purchase_cost"]
        effect = proposal["effect"]
        if set(price) != set(effect["multiplier"]) or len(price) != 1:
            raise ValueError("Bundle only supports one cost/effect currency per upgrade")
        currency = next(iter(price))
        out.setdefault("milestones", {})[unlock_id] = deepcopy(proposal["unlock_condition"])
        target = effect.get("target_producer")
        out.setdefault("actions", {})[upgrade_id] = {
            "cost": deepcopy(price), "max_level": 1,
            **({"multiplier": deepcopy(effect["multiplier"])} if target is None
               else {"boost_actions": {target: effect["multiplier"][currency]}}),
            "requires": [unlock_id],
        }
    build_model(out)
    return out


def _apply_policy(config, policy, proposal_order, placement):
    case = _policy(config, policy)
    priority = list(case["simulation"]["policy"].get("priority", ()))
    ids = [f"__bundle_upgrade_{i}" for i in proposal_order]
    if placement == "first":
        priority = ids + priority
    elif placement == "last":
        priority = priority + ids
    else:
        raise ValueError("Unknown purchase insertion")
    case["simulation"]["policy"]["priority"] = priority
    return case


def recommend_two_upgrade_portfolio(config, spec, *, max_single_candidates=8,
                                    max_pair_candidates=28,
                                    max_total_ticks=240000,
                                    single_report=None):
    """Evaluate pairs of qualified-or-unqualified shortlist candidates jointly.

    A pair qualifies only when BOTH new upgrades unlock and are purchased no
    later than the growth goal in every declared policy. Report individual
    timing, all original action displacement and best single comparator.
    This search is finite and never claims global optimality.
    """
    model = build_model(config)
    integer(max_single_candidates, 2)
    integer(max_pair_candidates, 1)
    integer(max_total_ticks, 1)
    if max_single_candidates > 16 or max_pair_candidates > 120 or max_total_ticks > 500000:
        raise ValueError("Portfolio candidate budget exceeds supported limits")
    if single_report is None:
        single_report = recommend_unlock_upgrade(
            config, spec, max_candidates=120,
            max_total_ticks=max_total_ticks)
    if not isinstance(single_report, dict) or "candidate_rankings" not in single_report:
        raise ValueError("Single upgrade evaluation is required")
    all_candidates = single_report["candidate_rankings"]
    if len(all_candidates) < 2:
        raise ValueError("Need at least two distinct new upgrade candidates")
    shortlist = all_candidates[:max_single_candidates]
    pairs = list(combinations(range(len(shortlist)), 2))[:max_pair_candidates]
    policies = spec["policies"]
    definitions = {spec["goal"]: validate_goal(config, spec["goal"])}
    targets = {key: amount(value) for key, value in spec["target_seconds"].items()}
    tolerance = amount(spec["relative_tolerance"])
    duration = amount(config["simulation"]["duration"])
    step = amount(config["simulation"]["step"])
    ticks_per_run = int((duration / step).to_integral_value(rounding=ROUND_CEILING)) + 1
    planned = ticks_per_run * len(policies) * (len(pairs) + 1)
    if (planned > max_total_ticks
            or (len(model.actions) + 2) * planned > 10_000_000):
        raise ValueError("Two-upgrade workload exceeds bounded simulation budget")
    baseline = {}
    baseline_usage = {}
    for policy in policies:
        name = policy["name"]
        run = configured_run(_policy(config, policy), record_samples=False)
        baseline[name] = goal_times(run, definitions)[spec["goal"]]
        baseline_usage[name] = _purchase_effects(run["events"], model.actions)

    evaluated = []
    for left_index, right_index in pairs:
        selected = [shortlist[left_index], shortlist[right_index]]
        proposed = _two_upgrade_model(config, selected)
        per_policy = {}
        all_pass = True
        all_observed = True
        worst = Decimal(0)
        sum_error = Decimal(0)
        for policy in policies:
            name = policy["name"]
            case = _apply_policy(
                proposed, policy, (1, 2), spec["purchase_insertion"])
            run = configured_run(case, record_samples=False)
            events = run["events"]
            time = goal_times(run, definitions)[spec["goal"]]
            unlocks = [_stamp(events, "milestone", f"__bundle_unlock_{i}")
                       for i in (1, 2)]
            purchases = [_stamp(events, "purchase", f"__bundle_upgrade_{i}")
                         for i in (1, 2)]
            complete = (
                time is not None and all(t is not None for t in unlocks + purchases)
                and all(unlocks[i] <= purchases[i] <= time for i in (0, 1)))
            all_observed = all_observed and complete
            error = abs(time - targets[name])/targets[name] if time is not None else None
            if error is not None:
                worst = max(worst, error)
                sum_error += error
            qualified = complete and error is not None and error <= tolerance
            constraints = {}
            for constraint, observed in (
                    ("unlock_target_seconds", unlocks),
                    ("purchase_target_seconds", purchases)):
                if constraint not in spec:
                    continue
                target_time = amount(spec[constraint][name])
                scores = []
                for item in observed:
                    delta = abs(item - target_time) if item is not None else None
                    accepted = (delta == 0 if target_time == 0 else
                                delta / target_time <= tolerance) if delta is not None else False
                    scores.append({"actual_seconds": item,
                                   "target_seconds": target_time,
                                   "absolute_error_seconds": delta,
                                   "within_window": accepted})
                    qualified = qualified and accepted
                constraints[constraint] = scores
            all_pass = all_pass and qualified
            usage = _purchase_effects(events, model.actions)
            changed_actions = {}
            for key in model.actions:
                before = baseline_usage[name]["first_purchase_seconds"][key]
                after = usage["first_purchase_seconds"][key]
                count_before = baseline_usage[name]["purchase_counts"][key]
                count_after = usage["purchase_counts"][key]
                changed_actions[key] = {
                    "before_count": count_before, "after_count": count_after,
                    "count_delta": count_after - count_before,
                    "first_before_seconds": before, "first_after_seconds": after,
                    "first_delta_seconds": (
                        after - before if before is not None and after is not None else None),
                }
            individual_times = [
                candidate["policies"][name]["modified_goal_seconds"]
                for candidate in selected
            ]
            standalone_errors = [
                abs(at - targets[name]) for at in individual_times if at is not None
            ]
            per_policy[name] = {
                "individual_upgrade_goal_seconds": individual_times,
                "pair_minus_each_single_seconds": [
                    time - single if time is not None and single is not None else None
                    for single in individual_times
                ],
                "pair_vs_best_single_absolute_target_error_seconds": (
                    abs(time - targets[name]) - min(standalone_errors)
                    if time is not None and standalone_errors else None
                ),
                "baseline_goal_seconds": baseline[name],
                "modified_goal_seconds": time,
                "target_seconds": targets[name],
                "relative_error": error,
                "within_window": qualified,
                "unlocks_seconds": unlocks,
                "purchases_seconds": purchases,
                "timing_constraints": constraints,
                "original_action_purchase_impact": changed_actions,
                "displaced_existing_action_ids": [
                    key for key, entry in changed_actions.items()
                    if entry["count_delta"] or entry["first_delta_seconds"]],
                "new_upgrades_both_purchased": complete,
            }
        evaluated.append({
            "shortlist_candidate_indices": [left_index, right_index],
            "new_upgrades": [
                {"unlock_condition": row["unlock_condition"],
                 "purchase_cost": row["purchase_cost"], "effect": row["effect"]}
                for row in selected],
            "qualified": all_pass,
            "all_policies_observed_both_before_goal": all_observed,
            "worst_goal_relative_error": worst if all_observed else None,
            "sum_goal_relative_error": sum_error if all_observed else None,
            "policies": per_policy,
        })
    ranking = sorted(evaluated, key=lambda row: (
        not row["qualified"],
        row["worst_goal_relative_error"] if row["worst_goal_relative_error"] is not None
        else Decimal("Infinity"),
        row["sum_goal_relative_error"] if row["sum_goal_relative_error"] is not None
        else Decimal("Infinity"),
        row["shortlist_candidate_indices"],
    ))
    qualifying = [row for row in ranking if row["qualified"]]
    return {
        "status": "qualified_two_upgrade_portfolio" if qualifying
        else "no_qualified_two_upgrade_portfolio",
        "goal": spec["goal"],
        "source_scope": "abstract whole economy model with proposed upgrades",
        "baseline_goal_seconds_by_policy": baseline,
        "best_single_upgrade": single_report["selected_upgrade"],
        "shortlisted_single_candidate_count": len(shortlist),
        "evaluated_pair_count": len(evaluated),
        "qualified_pair_count": len(qualifying),
        "selected_portfolio": qualifying[0] if qualifying else None,
        "portfolio_rankings": ranking,
        "planned_tick_count": planned,
        "original_game_reexecuted_with_new_content": False,
        "original_runtime_verified_for_new_content": False,
        "global_optimality_proven": False,
        "automatic_balance_ready": False,
    }


def original_tpt_two_upgrade_portfolio(spec, *, evidence_root=_ROOT,
                                       max_single_candidates=8,
                                       max_pair_candidates=28,
                                       max_total_ticks=240000):
    """Verify TPT original UI baseline before any pairwise hypothetical design."""
    source_check = tpt_original_upgrade_recommend(
        spec, evidence_root=evidence_root,
        max_candidates=120, max_total_ticks=max_total_ticks)
    if source_check["status"] == "blocked_original_tpt_ui_baseline":
        return {"status": "blocked_original_tpt_ui_baseline",
                "original_policy_gate": source_check["original_policy_gate"],
                "selected_portfolio": None,
                "original_runtime_verified_for_new_content": False}
    config = load_config(
        _ROOT / "balance/examples/tpt-p11-source-cache-buy-now.json")
    result = recommend_two_upgrade_portfolio(
        config, spec, max_single_candidates=max_single_candidates,
        max_pair_candidates=max_pair_candidates,
        max_total_ticks=max_total_ticks, single_report=source_check)
    result["original_policy_gate"] = source_check["original_policy_gate"]
    result["source_game_scope"] = (
        "TPT 1.3.1 frozen UI original P/p11/P for baseline only; "
        "two newly proposed upgrades were never present in native game")
    return result
